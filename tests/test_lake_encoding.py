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
from datasus_fetcher.lake import (  # noqa: E402
    DATASETS_REVISAO_1,
    REVISAO_DO_CONVERSOR,
    SOURCE_ID,
    converter,
)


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


def _footer_revision(lake: Path, dataset: str | None = None) -> set[int]:
    revs = set()
    root = lake / SOURCE_ID / dataset if dataset else lake / SOURCE_ID
    for parquet in root.rglob("*.parquet"):
        meta = pq.read_metadata(parquet).metadata or {}
        members = meta.get(b"quantilica.members")
        if members:
            revs |= {
                int(m.get("converter_revision", 0))
                for m in json.loads(members).values()
            }
        else:
            revs.add(int(meta.get(b"quantilica.converter_revision", 0)))
    return revs


def _parquets(lake: Path, dataset: str) -> dict[str, int]:
    """``{caminho relativo: mtime_ns}`` dos Parquets de um dataset."""
    root = lake / SOURCE_ID / dataset
    return {
        str(p.relative_to(root)): p.stat().st_mtime_ns for p in root.rglob("*.parquet")
    }


FIXTURES = Path(__file__).parent / "fixtures"
#: Um bruto de um dataset afetado e um de um não afetado.
AFETADO = ("DOAC1996.dbc", "sim-do-cid10")
NAO_AFETADO = ("PNAL1201.dbc", "sisprenatal-pn")


def _raw(tmp_path: Path) -> Path:
    raw = tmp_path / "raw"
    raw.mkdir()
    for nome, dataset in (AFETADO, NAO_AFETADO):
        (raw / dataset).mkdir()
        (raw / dataset / nome).write_bytes((FIXTURES / nome).read_bytes())
    return raw


def test_o_mapa_de_revisao_cobre_so_os_datasets_afetados():
    afetados = set(REVISAO_DO_CONVERSOR)
    assert afetados == DATASETS_REVISAO_1
    assert set(REVISAO_DO_CONVERSOR.values()) == {1}
    # todo id do mapa existe, e o mapa traz todos os ``sinan-*``
    assert afetados <= set(lake_module.meta.datasets)
    assert {d for d in lake_module.meta.datasets if d.startswith("sinan-")} <= afetados
    esperados = {
        "cnes-sr", "cnes-st", "sih-rd", "sih-rj", "sia-ab", "sia-aq", "sia-atd",
        "sinasc-dn", "sim-do-cid09", "sim-do-cid10", "sim-doinf-cid10",
        "sim-dofet-cid10", "sim-doext-cid10", "resp",
    }  # fmt: skip
    assert esperados <= afetados
    # fora do mapa: os que a correção não atinge, para o build nunca os reabrir
    for dataset in ("sia-pa", "sia-ps", "sih-sp", "cnes-pf", "sisprenatal-pn"):
        assert dataset not in afetados


def test_o_lake_grava_a_revisao_so_nos_datasets_afetados(tmp_path: Path):
    raw, lake = _raw(tmp_path), tmp_path / "lake"
    assert not converter.convert(raw, lake).errors
    assert _footer_revision(lake, AFETADO[1]) == {1}
    assert _footer_revision(lake, NAO_AFETADO[1]) == {0}


def test_lake_publicado_sem_revisao_reconverte_so_o_afetado_sem_force(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    raw, lake = _raw(tmp_path), tmp_path / "lake"
    # o lake como foi publicado: sem revisão nenhuma nos rodapés
    with monkeypatch.context() as m:
        m.setattr(lake_module, "REVISAO_DO_CONVERSOR", {})
        res = converter.convert(raw, lake)
        assert (res.converted, res.skipped, res.errors) == (2, 0, [])
        assert converter.convert(raw, lake).skipped == 2
    assert _footer_revision(lake) == {0}
    afetado = _parquets(lake, AFETADO[1])
    nao_afetado = _parquets(lake, NAO_AFETADO[1])
    assert afetado and nao_afetado

    # sem ``--force`` e sem variável de ambiente: o afetado é regravado, o outro não
    res = converter.convert(raw, lake)
    assert (res.converted, res.skipped, res.errors) == (1, 1, [])
    assert _footer_revision(lake, AFETADO[1]) == {1}
    assert _footer_revision(lake, NAO_AFETADO[1]) == {0}
    novo = _parquets(lake, AFETADO[1])
    assert novo.keys() == afetado.keys()
    assert all(novo[k] != afetado[k] for k in afetado)  # todas as partições
    assert _parquets(lake, NAO_AFETADO[1]) == nao_afetado  # nenhuma

    # a segunda rodada não reabre nada
    res = converter.convert(raw, lake)
    assert (res.converted, res.skipped, res.errors) == (0, 2, [])
    assert _parquets(lake, AFETADO[1]) == novo
    assert _parquets(lake, NAO_AFETADO[1]) == nao_afetado


def test_a_revisao_maior_de_um_dataset_reconverte_so_ele(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    raw, lake = _raw(tmp_path), tmp_path / "lake"
    assert converter.convert(raw, lake).converted == 2
    mapa = {**REVISAO_DO_CONVERSOR, AFETADO[1]: 2}
    monkeypatch.setattr(lake_module, "REVISAO_DO_CONVERSOR", mapa)
    res = converter.convert(raw, lake)
    assert (res.converted, res.skipped) == (1, 1)
    assert _footer_revision(lake, AFETADO[1]) == {2}
    assert converter.convert(raw, lake).skipped == 2
