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


def _dbf(path: Path, rows: list[tuple[bytes, bytes]], language: int) -> Path:
    """.dbf com um campo C(8) ``CNS``, um N(3) ``QTD`` e os deslocamentos zerados."""
    fields = [(b"CNS", b"C", 8, 0), (b"QTD", b"N", 3, 0)]
    descriptors = b"".join(
        name.ljust(11, b"\0") + kind + b"\0" * 4 + bytes([length, dec]) + b"\0" * 14
        for name, kind, length, dec in fields
    )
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
