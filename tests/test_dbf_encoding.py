"""Bytes 0x80-0x9F no texto: o fastdbf (cp1252) e o dbfread (latin1) divergem.

Os campos de CNS e CPF pseudonimizados do DATASUS (``AP_CNSPCN`` do SIA, ``CPF_PROF``
do CNES-PF) trazem esses bytes. A checagem das primeiras linhas contra o dbfread
mandava o pedaço inteiro para o dbfread, cerca de 30x mais lento; agora o pedaço é
relido pelo fastdbf e o texto convertido para o que o dbfread entrega.
"""

import logging
import struct
from pathlib import Path

import pytest

pl = pytest.importorskip("polars")
pytest.importorskip("fastdbf")
dbfread = pytest.importorskip("dbfread")

from datasus_fetcher import reader  # noqa: E402


def _dbf(
    path: Path,
    rows: list[tuple[bytes, bytes]],
    language: int,
    offsets: bool = False,
) -> Path:
    """.dbf com um campo C(8) ``CNS``, um N(3) ``QTD`` e os deslocamentos zerados.

    Com ``offsets`` os deslocamentos vêm gravados (o arquivo não passa pelos pedaços).
    """
    fields = [(b"CNS", b"C", 8, 0), (b"QTD", b"N", 3, 0)]
    descriptors = b""
    pos = 1
    for name, kind, length, dec in fields:
        shift = struct.pack("<I", pos if offsets else 0)
        descriptors += (
            name.ljust(11, b"\0") + kind + shift + bytes([length, dec]) + b"\0" * 14
        )
        pos += length
    header_len = 32 + len(descriptors) + 1
    record_len = 1 + sum(f[2] for f in fields)
    head = struct.pack("<BBBBIHH", 3, 24, 1, 1, len(rows), header_len, record_len)
    head += b"\0" * 17 + bytes([language]) + b"\0\0"
    records = b"".join(b" " + cns.ljust(8) + qtd.rjust(3) for cns, qtd in rows)
    path.write_bytes(head + descriptors + b"\r" + records + b"\x1a")
    return path


ROWS = [
    (b"A\x82\x84B", b"1"),
    (b"\x80\x9fxyz", b"22"),
    (b"plain", b"3"),
    (b"\x81\x8d\x8f\x90\x9d", b"4"),
]


@pytest.mark.parametrize("language", [0x00, 0x58])
def test_bytes_c1_voltam_como_no_dbfread_sem_usar_o_dbfread(
    tmp_path: Path, monkeypatch, language
):
    path = _dbf(tmp_path / "x.dbf", ROWS, language)
    esperado = [r["CNS"] for r in dbfread.DBF(str(path), encoding="latin1")]
    assert "\x82\x84" in esperado[0]

    def proibido(*_a, **_k):
        raise AssertionError("o pedaço devia ser relido pelo fastdbf")

    monkeypatch.setattr(reader, "_read_dbf_dbfread", proibido)
    frame = reader.read_dbf(path)
    assert frame["CNS"].to_list() == esperado
    assert frame["QTD"].to_list() == [1, 22, 3, 4]


def test_a_releitura_nao_altera_o_arquivo_de_origem(tmp_path: Path):
    path = _dbf(tmp_path / "x.dbf", ROWS, 0x00)
    antes = path.read_bytes()
    reader.read_dbf(path)
    assert path.read_bytes() == antes


def test_codificacao_que_nao_e_latin1_continua_no_dbfread(tmp_path: Path, caplog):
    path = _dbf(tmp_path / "x.dbf", ROWS, 0x58)
    with caplog.at_level(logging.WARNING, logger=reader.__name__):
        frame = reader.read_dbf(path, encoding="cp437")
    esperado = [r["CNS"] for r in dbfread.DBF(str(path), encoding="cp437")]
    assert frame["CNS"].to_list() == esperado
    assert [r for r in caplog.records if "divergiu" in r.getMessage()]


def test_texto_cp1252_vira_latin1_so_nos_27_caracteres():
    frame = pl.DataFrame({"A": ["x€‚Ÿ", "ç\u0081", None], "N": [1, 2, 3]})
    out = reader._latin1_text(frame)  # noqa: SLF001
    assert out["A"].to_list() == ["x\x80\x82\x9f", "ç\x81", None]
    assert out["N"].to_list() == [1, 2, 3]
    assert len(reader._CP1252_TO_LATIN1) == 27  # noqa: SLF001


def test_coluna_nao_textual_sem_valores_vira_null_como_no_dbfread():
    frame = pl.DataFrame(
        {
            "S": pl.Series([None, None], dtype=pl.String),
            "I": pl.Series([None, None], dtype=pl.Int64),
            "J": [1, None],
        }
    )
    out = reader._null_like_dbfread(frame)  # noqa: SLF001
    assert out.schema["S"] == pl.String
    assert out.schema["I"] == pl.Null
    assert out.schema["J"] == pl.Int64


LANGUAGES = [0x00, 0x02, 0x25, 0x35, 0x58]
# Texto do DATASUS depois da linha 50 (a checagem contra o dbfread só vê as primeiras).
LONG_ROWS = (
    [(f"ok{i:03d}".encode(), str(i % 100).encode()) for i in range(60)]
    + [
        (b"AVCB N\xba", b"1"),
        (b"S\xe3o Jo\xe3", b"2"),
        (b"\xe9\xe7\xf5\xfc\xff", b"3"),
        (b"\x80\x81\x8d\x8f\x90\x9d\x9f", b"4"),
    ]
    + [(f"fim{i:03d}".encode(), b"5") for i in range(40)]
)


def _reference(path: Path) -> dict[str, list]:
    table = dbfread.DBF(str(path), encoding="latin1", ignore_missing_memofile=True)
    records = list(table)
    return {
        "CNS": [r["CNS"] for r in records],
        "QTD": [r["QTD"] for r in records],
    }


@pytest.mark.parametrize("offsets", [False, True])
@pytest.mark.parametrize("language", LANGUAGES)
def test_acento_depois_da_linha_50_sai_como_no_dbfread_em_todas_as_linhas(
    tmp_path: Path, monkeypatch, language, offsets
):
    """Sem a checagem das primeiras linhas e sem o dbfread: só a decodificação conta."""
    path = _dbf(tmp_path / "x.dbf", LONG_ROWS, language, offsets)
    esperado = _reference(path)
    assert "ºo".strip() and any("\xba" in v for v in esperado["CNS"])

    def proibido(*_a, **_k):
        raise AssertionError("o pedaço devia ser lido só pelo fastdbf")

    monkeypatch.setattr(reader, "_read_dbf_dbfread", proibido)
    monkeypatch.setattr(reader, "_fastdbf_mismatch", lambda *_a, **_k: None)
    antes = path.read_bytes()
    frame = reader.read_dbf(path)
    assert frame["CNS"].to_list() == esperado["CNS"]
    assert frame["QTD"].to_list() == esperado["QTD"]
    assert not any("\ufffd" in v for v in frame["CNS"])
    assert path.read_bytes() == antes


@pytest.mark.parametrize("language", LANGUAGES)
def test_os_256_bytes_saem_como_no_dbfread(tmp_path: Path, language):
    valores = [b for b in range(256) if b not in (0x00, 0x0D)]
    rows = [(b"x" + bytes([b]) + b"y", b"1") for b in valores]
    path = _dbf(tmp_path / "b.dbf", rows, language, offsets=True)
    esperado = _reference(path)["CNS"]
    assert esperado == ["x" + chr(b) + "y" for b in valores]
    assert reader.read_dbf(path)["CNS"].to_list() == esperado


def test_pedaco_com_caractere_fora_do_latin1_cai_no_dbfread(
    tmp_path: Path, monkeypatch, caplog
):
    """Se a decodificação voltasse a errar, o aviso e o dbfread valem para o pedaço."""
    path = _dbf(tmp_path / "x.dbf", LONG_ROWS, 0x00)
    monkeypatch.setattr(reader, "_read_dbf_latin1", reader._read_dbf_fastdbf)  # noqa: SLF001
    monkeypatch.setattr(reader, "_fastdbf_mismatch", lambda *_a, **_k: None)
    with caplog.at_level(logging.WARNING, logger=reader.__name__):
        frame = reader.read_dbf(path)
    assert frame["CNS"].to_list() == _reference(path)["CNS"]
    assert [r for r in caplog.records if "fora do latin1" in r.getMessage()]


def test_so_o_latin1_e_forcado_a_cp1252(tmp_path: Path, monkeypatch):
    rows = [(b"S\xe3o", b"1"), (b"Jo\xe3o", b"2")]
    path = _dbf(tmp_path / "x.dbf", rows, 0x58, offsets=True)

    def proibido(*_a, **_k):
        raise AssertionError("só o latin1 passa pela leitura forçada")

    monkeypatch.setattr(reader, "_read_dbf_latin1", proibido)
    frame = reader.read_dbf(path, encoding="cp1252")
    assert frame["CNS"].to_list() == ["São", "João"]
