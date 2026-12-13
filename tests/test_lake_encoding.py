"""O texto acentuado chega certo ao lake: caminho em memória, em fluxo e a revisão."""

import json
import struct
from pathlib import Path

import pytest

pl = pytest.importorskip("polars")
pytest.importorskip("fastdbf")
pytest.importorskip("dbfread")
pytest.importorskip("quantilica.analytics.lake")
pytest.importorskip("duckdb")
pq = pytest.importorskip("pyarrow.parquet")

import datasus_fetcher.lake as lake_module  # noqa: E402
from datasus_fetcher import _decode_pool  # noqa: E402
from datasus_fetcher.lake import CONVERTER_REVISION, SOURCE_ID, converter  # noqa: E402

FIXTURE_DBC = Path(__file__).parent / "fixtures" / "DOAC1996.dbc"


def _member(path: Path, rows: list[bytes], language: int) -> Path:
    """.dbf com ``AUD_JUST`` C(24) e ``VAL_TOT`` N(5), deslocamentos zerados."""
    fields = [(b"AUD_JUST", b"C", 24), (b"VAL_TOT", b"N", 5)]
    descriptors = b"".join(
        n.ljust(11, b"\0") + k + b"\0" * 4 + bytes([ln, 0]) + b"\0" * 14
        for n, k, ln in fields
    )
    header_len = 32 + len(descriptors) + 1
    record_len = 1 + sum(f[2] for f in fields)
    head = struct.pack("<BBBBIHH", 3, 24, 1, 1, len(rows), header_len, record_len)
    head += b"\0" * 17 + bytes([language]) + b"\0\0"
    records = b"".join(b" " + t.ljust(24) + b"1".rjust(5) for t in rows)
    path.write_bytes(head + descriptors + b"\r" + records + b"\x1a")
    return path


# Depois da linha 50 (a checagem das primeiras linhas contra o dbfread não chega lá).
ROWS = (
    [f"sem acento {i}".encode() for i in range(80)]
    + [b"INFORMA\x80AO", b"T\x82CNICA", b"INTERNA\x87aO", b"J\xa0", b"Paran\xa0"]
    + [b"fim"] * 20
)
ESPERADO = {
    0x02: ["INFORMAÇAO", "TéCNICA", "INTERNAçaO", "Já", "Paraná"],
    # em latin1 o 0xA0 é o espaço inseparável e o ``wrangle_datasus`` apara o texto
    0x00: ["INFORMA\x80AO", "T\x82CNICA", "INTERNA\x87aO", "J", "Paran"],
}


@pytest.mark.parametrize("language", [0x02, 0x00])
def test_o_acento_depois_da_linha_50_chega_ao_parquet_em_memoria_e_em_fluxo(
    tmp_path: Path, language
):
    path = _member(tmp_path / "x.dbf", ROWS, language)
    frame = _decode_pool.decode_frame(path, "sih-rd")
    assert frame["aud_just"][80:85].to_list() == ESPERADO[language]
    assert not any("�" in v for v in frame["aud_just"])

    em_memoria = tmp_path / "memoria.parquet"
    em_fluxo = tmp_path / "fluxo.parquet"
    _decode_pool.write_member_parquet(frame, em_memoria)
    assert _decode_pool.stream_member_parquet(path, "sih-rd", em_fluxo)
    assert pl.read_parquet(em_fluxo).equals(pl.read_parquet(em_memoria))
    assert pl.read_parquet(em_fluxo)["aud_just"][80:85].to_list() == ESPERADO[language]


def test_o_pool_decodifica_em_processo_filho_com_a_pagina_do_byte_29(tmp_path: Path):
    path = _member(tmp_path / "x.dbf", ROWS, 0x02)
    out = tmp_path / "filho.parquet"
    _decode_pool.write_member(path, "sih-rd", out)
    assert pl.read_parquet(out)["aud_just"][80:85].to_list() == ESPERADO[0x02]


def _footer_revision(lake: Path) -> set[int]:
    revs = set()
    for parquet in (lake / SOURCE_ID).rglob("*.parquet"):
        meta = pq.read_metadata(parquet).metadata or {}
        members = meta.get(b"quantilica.members")
        if members:
            revs |= {
                int(m.get("converter_revision", 0))
                for m in json.loads(members).values()
            }
        elif b"quantilica.converter_revision" in meta:
            revs.add(int(meta[b"quantilica.converter_revision"]))
    return revs


def _raw(tmp_path: Path) -> Path:
    raw = tmp_path / "raw"
    raw.mkdir()
    (raw / "DOAC1996.dbc").write_bytes(FIXTURE_DBC.read_bytes())
    return raw


def test_o_lake_grava_a_revisao_do_conversor(tmp_path: Path):
    raw, lake = _raw(tmp_path), tmp_path / "lake"
    assert not converter.convert(raw, lake).errors
    assert CONVERTER_REVISION >= 1
    assert _footer_revision(lake) == {CONVERTER_REVISION}


def test_if_converter_older_reconverte_so_o_que_tem_revisao_menor(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    raw, lake = _raw(tmp_path), tmp_path / "lake"
    monkeypatch.setattr(lake_module, "CONVERTER_REVISION", 1)
    assert converter.convert(raw, lake).converted == 1
    # sem a opção, a mesma revisão ou outra não muda a decisão de pular
    monkeypatch.setattr(lake_module, "CONVERTER_REVISION", 2)
    assert converter.convert(raw, lake).skipped == 1
    # com a opção, o que está com revisão menor é reconvertido (uma vez)
    monkeypatch.setenv("QUANTILICA_IF_CONVERTER_OLDER", "1")
    res = converter.convert(raw, lake)
    assert (res.converted, res.skipped) == (1, 0)
    assert _footer_revision(lake) == {2}
    assert converter.convert(raw, lake).skipped == 1
