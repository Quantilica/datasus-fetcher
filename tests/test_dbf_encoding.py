"""Página de código do texto: o byte 29 manda, e o fastdbf não o decodifica certo.

O fastdbf decodifica o texto pelo byte 29 (``U+FFFD`` com 0x00 ou 0x35, cirílico com
0x02 ou 0x25) e o DATASUS grava ali 0x00, 0x02, 0x03, 0x25, 0x35, 0x57 ou 0x58 sem
relação com o texto, e a checagem das primeiras linhas contra o dbfread deixava passar o
acento depois da linha 50. O texto sai agora na página de código que o byte 29 diz
(cp850 com 0x02) ou, nos demais, em latin1; o
fastdbf lê sempre como cp1252 e o texto é convertido por tabela, a mesma coisa que o
dbfread faz byte a byte.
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
    fields: list[tuple[bytes, bytes, int]],
    rows: list[list[bytes]],
    language: int,
    offsets: bool = False,
) -> Path:
    """.dbf com os campos ``(nome, tipo, tamanho)``; os deslocamentos ficam zerados.

    Com ``offsets`` os deslocamentos vêm gravados (o arquivo não passa pelos pedaços).
    """
    descriptors = b""
    pos = 1
    for name, kind, length in fields:
        shift = struct.pack("<I", pos if offsets else 0)
        descriptors += (
            name.ljust(11, b"\0") + kind + shift + bytes([length, 0]) + b"\0" * 14
        )
        pos += length
    header_len = 32 + len(descriptors) + 1
    record_len = 1 + sum(f[2] for f in fields)
    head = struct.pack("<BBBBIHH", 3, 24, 1, 1, len(rows), header_len, record_len)
    head += b"\0" * 17 + bytes([language]) + b"\0\0"
    records = b""
    for row in rows:
        records += b" "
        for (_, kind, length), value in zip(fields, row, strict=True):
            records += value.rjust(length) if kind == b"N" else value.ljust(length)
    path.write_bytes(head + descriptors + b"\r" + records + b"\x1a")
    return path


TEXT = [(b"CNS", b"C", 20), (b"QTD", b"N", 3)]


def _text_dbf(path, rows, language, offsets=False):
    return _dbf(path, TEXT, [[cns, qtd] for cns, qtd in rows], language, offsets)


def _reference(path: Path, codec: str) -> dict[str, list]:
    """O que o dbfread entrega, byte a byte, na página de código ``codec``."""
    table = dbfread.DBF(
        str(path),
        encoding=codec,
        ignore_missing_memofile=True,
        char_decode_errors=reader.DBF_DECODE_ERRORS,
    )
    records = list(table)
    return {"CNS": [r["CNS"] for r in records], "QTD": [r["QTD"] for r in records]}


def _codec(language: int) -> str:
    return reader.DBF_CODEPAGES.get(language, "latin1")


ROWS = [
    (b"A\x82\x84B", b"1"),
    (b"\x80\x9fxyz", b"22"),
    (b"plain", b"3"),
    (b"\x81\x8d\x8f\x90\x9d", b"4"),
]
LANGUAGES = [0x00, 0x02, 0x03, 0x25, 0x35, 0x57, 0x58]
# Texto do DATASUS depois da linha 50 (a checagem contra o dbfread só vê as primeiras).
LONG_ROWS = (
    [(f"ok{i:03d}".encode(), str(i % 100).encode()) for i in range(60)]
    + [
        (b"AVCB N\xba", b"1"),
        (b"S\xe3o Jo\xe3", b"2"),
        (b"\xe9\xe7\xf5\xfc\xff", b"3"),
        (b"\x80\x81\x8d\x8f\x90\x9d\x9f", b"4"),
        (b"INFORMA\x80AO", b"5"),
    ]
    + [(f"fim{i:03d}".encode(), b"5") for i in range(40)]
)


def _forbid_dbfread(monkeypatch):
    def proibido(*_a, **_k):
        raise AssertionError("o pedaço devia ser lido só pelo fastdbf")

    monkeypatch.setattr(reader, "_read_dbf_dbfread", proibido)
    monkeypatch.setattr(reader, "_fastdbf_mismatch", lambda *_a, **_k: None)


@pytest.mark.parametrize("language", [0x00, 0x58])
def test_bytes_c1_saem_como_no_dbfread_sem_usar_o_dbfread(
    tmp_path: Path, monkeypatch, language
):
    path = _text_dbf(tmp_path / "x.dbf", ROWS, language)
    esperado = _reference(path, _codec(language))

    def proibido(*_a, **_k):
        raise AssertionError("o pedaço devia ser lido pelo fastdbf")

    monkeypatch.setattr(reader, "_read_dbf_dbfread", proibido)
    frame = reader.read_dbf(path)
    assert frame["CNS"].to_list() == esperado["CNS"]
    assert frame["QTD"].to_list() == [1, 22, 3, 4]


def test_a_leitura_nao_altera_o_arquivo_de_origem(tmp_path: Path):
    path = _text_dbf(tmp_path / "x.dbf", ROWS, 0x00)
    antes = path.read_bytes()
    reader.read_dbf(path)
    assert path.read_bytes() == antes


def test_codificacao_explicita_que_nao_e_latin1_continua_no_dbfread(
    tmp_path: Path, caplog
):
    path = _text_dbf(tmp_path / "x.dbf", ROWS, 0x58)
    with caplog.at_level(logging.WARNING, logger=reader.__name__):
        frame = reader.read_dbf(path, encoding="cp437")
    esperado = [r["CNS"] for r in dbfread.DBF(str(path), encoding="cp437")]
    assert frame["CNS"].to_list() == esperado
    assert [r for r in caplog.records if "divergiu" in r.getMessage()]


def test_so_a_codificacao_automatica_e_a_latin1_passam_pela_leitura_forcada(
    tmp_path: Path, monkeypatch
):
    rows = [(b"S\xe3o", b"1"), (b"Jo\xe3o", b"2")]
    path = _text_dbf(tmp_path / "x.dbf", rows, 0x58, offsets=True)

    def proibido(*_a, **_k):
        raise AssertionError("só auto e latin1 passam pela leitura forçada")

    monkeypatch.setattr(reader, "_read_dbf_text", proibido)
    frame = reader.read_dbf(path, encoding="cp1252")
    assert frame["CNS"].to_list() == ["São", "João"]


@pytest.mark.parametrize("nome", ["dbf-auto-latin1", "dbf_auto_latin1"])
def test_o_codec_automatico_e_achado_com_hifen_e_com_sublinhado(nome: str):
    """O Python 3.15 passa o nome como foi pedido; os anteriores trocam "-" por "_"."""
    achado = reader._search_auto_codec(nome)
    assert achado is not None
    assert achado.decode(b"\xc1gua")[0] == "Água"
    assert reader._search_auto_codec("dbf-auto-outra") is None


def test_a_tabela_de_paginas_so_traz_o_que_foi_conferido_no_bruto():
    assert reader.DBF_CODEPAGES == {0x02: "cp850"}


def test_tabela_de_bytes_do_latin1_so_tem_os_27_caracteres_do_cp1252():
    keys, values = reader._cp1252_to_latin1(None)  # noqa: SLF001
    # 27 do cp1252 nos bytes 0x80-0x9F; o 0xA0 não difere sem substituição
    assert len(keys) == 27
    assert dict(zip(keys, values, strict=True))["€"] == "\x80"
    assert reader._latin1_to_codec("latin1") == ([], [])  # noqa: SLF001


@pytest.mark.parametrize("offsets", [False, True])
@pytest.mark.parametrize("language", LANGUAGES)
def test_acento_depois_da_linha_50_sai_como_no_dbfread_em_todas_as_linhas(
    tmp_path: Path, monkeypatch, language, offsets
):
    """Sem a checagem das primeiras linhas e sem o dbfread: só a decodificação conta."""
    path = _text_dbf(tmp_path / "x.dbf", LONG_ROWS, language, offsets)
    esperado = _reference(path, _codec(language))
    _forbid_dbfread(monkeypatch)
    antes = path.read_bytes()
    frame = reader.read_dbf(path)
    assert frame["CNS"].to_list() == esperado["CNS"]
    assert frame["QTD"].to_list() == esperado["QTD"]
    assert not any("�" in v for v in frame["CNS"])
    assert path.read_bytes() == antes


def test_cp850_do_byte_02_vira_texto_portugues(tmp_path: Path):
    rows = [(b"INFORMA\x80AO", b"1"), (b"T\x82CNICA", b"2"), (b"INTERNA\x87aO", b"3")]
    path = _text_dbf(tmp_path / "x.dbf", rows, 0x02)
    frame = reader.read_dbf(path)
    assert frame["CNS"].to_list() == ["INFORMAÇAO", "TéCNICA", "INTERNAçaO"]
    # latin1 explícito continua latin1
    latin1 = reader.read_dbf(path, encoding="latin1")
    assert latin1["CNS"][1] == "T\x82CNICA"


@pytest.mark.parametrize("language", [0x00, 0x02, 0x03, 0x58])
def test_os_256_bytes_saem_como_no_dbfread(tmp_path: Path, language):
    valores = [b for b in range(256) if b not in (0x00, 0x0D, 0x1A)]
    rows = [(b"x" + bytes([b]) + b"y", b"1") for b in valores]
    path = _text_dbf(tmp_path / "b.dbf", rows, language, offsets=True)
    esperado = _reference(path, _codec(language))["CNS"]
    assert len(esperado) == len(rows)
    assert reader.read_dbf(path)["CNS"].to_list() == esperado


# Fim de campo: o fastdbf apara o espaço inseparável (0xA0 em cp1252), e em cp850 o 0xA0
# é o ``á`` de ``Já`` e ``Paraná``; o 0x85 (``à`` em cp850, NEL em latin1) é o outro
# byte que um aparo por espaço Unicode levaria.
FIM_DE_CAMPO = [
    (b"J\xa0", b"1"),
    (b"Paran\xa0", b"2"),
    (b"\xa0A", b"3"),
    (b"\xa0", b"4"),
    (b"ab\xa0  ", b"5"),
    (b"a\xa0\xa0", b"6"),
    (b"\xe0\x85", b"7"),
    (b"\x85", b"8"),
    (b"x\xa0y", b"9"),
]


@pytest.mark.parametrize("language", LANGUAGES)
def test_bytes_no_fim_do_campo_nao_somem(tmp_path: Path, monkeypatch, language):
    rows = [(f"r{i:03d}".encode(), b"0") for i in range(60)] + FIM_DE_CAMPO
    path = _text_dbf(tmp_path / "x.dbf", rows, language)
    esperado = _reference(path, _codec(language))["CNS"]
    assert esperado[60].endswith(chr(0xA0).encode("latin1").decode(_codec(language)))
    _forbid_dbfread(monkeypatch)
    assert reader.read_dbf(path)["CNS"].to_list() == esperado


def test_o_fim_de_campo_com_a0_em_cp850_e_a_com_acento(tmp_path: Path):
    path = _text_dbf(tmp_path / "x.dbf", [(b"J\xa0", b"1"), (b"Paran\xa0", b"2")], 0x02)
    assert reader.read_dbf(path)["CNS"].to_list() == ["Já", "Paraná"]


def test_pedaco_que_ja_usa_o_byte_escolhido_para_o_a0_usa_o_proximo(tmp_path: Path):
    rows = [(b"a\x7f", b"1"), (b"J\xa0", b"2"), (b"\xa0\x7f\x1f", b"3")]
    path = _text_dbf(tmp_path / "x.dbf", rows, 0x02)
    esperado = _reference(path, "cp850")["CNS"]
    assert reader.read_dbf(path)["CNS"].to_list() == esperado
    body, partner = reader._substitute_a0(path.read_bytes()[97:])  # noqa: SLF001
    assert partner == 0x1E and b"\xa0" not in body


@pytest.mark.parametrize("language", [0x00, 0x02, 0x58])
def test_varios_pedacos_com_acento_depois_da_linha_50_de_cada_um(
    tmp_path: Path, monkeypatch, language
):
    rows = []
    for i in range(300):
        text = b"S\xe3o J\xa0" if i % 100 in (70, 90) else f"ok{i:03d}".encode()
        rows.append((text, str(i % 100).encode()))
    path = _text_dbf(tmp_path / "x.dbf", rows, language)
    esperado = _reference(path, _codec(language))
    pedacos = list(reader.iter_dbf_frames(path, chunk_bytes=100 * 24))
    assert len(pedacos) >= 3
    _forbid_dbfread(monkeypatch)
    frame = reader.read_dbf(path, chunk_bytes=100 * 24)
    assert frame["CNS"].to_list() == esperado["CNS"]
    assert frame["QTD"].to_list() == esperado["QTD"]


def test_pedaco_com_caractere_impossivel_em_cp1252_cai_no_dbfread(
    tmp_path: Path, monkeypatch, caplog
):
    """Se a decodificação voltasse a errar, o aviso e o dbfread valem para o pedaço."""
    path = _text_dbf(tmp_path / "x.dbf", LONG_ROWS, 0x00)
    original = reader._read_dbf_fastdbf  # noqa: SLF001
    monkeypatch.setattr(
        reader, "_read_dbf_fastdbf_ansi", lambda p: (original(p), None, False)
    )
    monkeypatch.setattr(reader, "_fastdbf_mismatch", lambda *_a, **_k: None)
    with caplog.at_level(logging.WARNING, logger=reader.__name__):
        frame = reader.read_dbf(path)
    assert frame["CNS"].to_list() == _reference(path, "latin1")["CNS"]
    assert [r for r in caplog.records if "página de código errada" in r.getMessage()]


def test_coluna_vazia_mantem_o_tipo_do_campo(tmp_path: Path):
    """Data em branco continua ``Date``: o tipo não depende de haver C1 no começo."""
    fields = [(b"CNS", b"C", 8), (b"DT", b"D", 8), (b"QTD", b"N", 3)]
    rows = [[b"A\x82\x84B", b"", b"1"]] + [[b"plain", b"", b"2"]] * 5
    path = _dbf(tmp_path / "x.dbf", fields, rows, 0x00)
    frame = reader.read_dbf(path)
    assert frame.schema["DT"] == pl.Date
    assert frame["DT"].null_count() == 6
    assert frame["CNS"][0] == "A\x82\x84B"


def test_texto_de_so_ascii_nao_passa_por_tabela(tmp_path: Path, monkeypatch):
    path = _text_dbf(tmp_path / "x.dbf", [(b"abc", b"1")] * 5, 0x02)
    monkeypatch.setattr(
        reader,
        "_cp1252_to_latin1",
        lambda *_a: (_ for _ in ()).throw(AssertionError("sem tabela")),
    )
    assert reader.read_dbf(path)["CNS"].to_list() == ["abc"] * 5


def test_pedaco_cp850_sem_byte_livre_para_o_a0_cai_no_dbfread(
    tmp_path: Path, monkeypatch, caplog
):
    """Bytes aleatórios (CNS pseudonimizado) ocupam os candidatos: sem troca segura."""
    lixo = bytes(reader._A0_PARTNERS)  # noqa: SLF001
    rows = [(b"J\xa0", b"1"), (b"Paran\xa0", b"2"), (lixo, b"3")]
    path = _text_dbf(tmp_path / "x.dbf", rows, 0x02)
    with caplog.at_level(logging.WARNING, logger=reader.__name__):
        frame = reader.read_dbf(path)
    assert frame["CNS"].to_list() == _reference(path, "cp850")["CNS"]
    assert frame["CNS"][:2].to_list() == ["Já", "Paraná"]
    assert [r for r in caplog.records if "sem byte livre" in r.getMessage()]


@pytest.mark.parametrize("language", [0x00, 0x58])
def test_pedaco_latin1_sem_byte_livre_decide_o_utf8_como_um_com_byte_livre(
    tmp_path: Path, caplog, language
):
    """``N\\xc3\\xa0``: o fastdbf apararia o 0xA0 e o valor sairia ``NÃ`` num pedaço."""
    lixo = bytes(reader._A0_PARTNERS)  # noqa: SLF001
    rows = [(b"N\xc3\xa0", b"1"), (b"Paran\xc3\xa1", b"2")]
    livre = reader.read_dbf(_text_dbf(tmp_path / "a.dbf", rows, language))
    ocupado_path = _text_dbf(tmp_path / "b.dbf", [*rows, (lixo, b"3")], language)
    with caplog.at_level(logging.WARNING, logger=reader.__name__):
        ocupado = reader.read_dbf(ocupado_path)
    assert livre["CNS"].to_list() == ["Nà", "Paraná"]
    assert ocupado["CNS"][:2].to_list() == livre["CNS"].to_list()
    assert [r for r in caplog.records if "sem byte livre" in r.getMessage()]


def test_a0_em_campo_numerico_com_byte_livre_vai_ao_dbfread_sem_corromper(
    tmp_path: Path, caplog
):
    """O 0xA0 trocado vira lixo no número: o fastdbf recusa e o dbfread lê o pedaço."""
    fields = [(b"CNS", b"C", 12), (b"QTD", b"N", 4)]
    rows = [[b"J\xa0", b"12"], [b"Paran\xa0", b"7"], [b"x", b"3\xa0"]]
    path = _dbf(tmp_path / "x.dbf", fields, rows, 0x02)
    with caplog.at_level(logging.DEBUG, logger=reader.__name__):
        frame = reader.read_dbf(path)
    assert frame["CNS"].to_list() == ["Já", "Paraná", "x"]
    assert frame["QTD"].to_list() == [12, 7, 3]
    assert [r for r in caplog.records if "fastdbf falhou" in r.getMessage()]
    assert not any("\ufffd" in v for v in frame["CNS"])


# --- UTF-8 por valor ---------------------------------------------------------------
# Parte do SINAN (byte 29 = 0x00) traz UTF-8 misturado ao latin1 e ao cp850, na mesma
# coluna. O valor é UTF-8 se os bytes >= 0x80 formam UTF-8 válido e todo caractere não
# ASCII está em ``UTF8_TEXT_CHARS``; senão vale a página do byte 29.

MISTURA = [
    (b"pr\xc3\xa9-exposi\xc3\xa7\xc3\xa3o", b"1"),  # UTF-8: pré-exposição
    (b"HIPERTENS\xc3O", b"2"),  # latin1: o Ã de ``HIPERTENSÃO`` termina em ASCII
    (b"AUTOLES\xe3O", b"3"),  # latin1: ã
    (b"R$ 5 \xe2\x82\xac", b"4"),  # UTF-8: euro
    (b"m\xc2\xb2 e 1\xc2\xba", b"5"),  # UTF-8: m² e 1º
    (b"N\xc7O", b"6"),  # cp850/latin1: Ç
]


@pytest.mark.parametrize("language", [0x00, 0x58, 0x02])
def test_utf8_e_a_pagina_na_mesma_coluna(tmp_path: Path, language):
    rows = [(f"r{i:03d}".encode(), b"0") for i in range(60)] + MISTURA
    path = _text_dbf(tmp_path / "x.dbf", rows, language)
    out = reader.read_dbf(path)["CNS"].to_list()[60:]
    codec = _codec(language)
    assert out[0] == "pré-exposição"
    assert out[3] == "R$ 5 €"
    assert out[4] == "m² e 1º"
    # o que não é UTF-8 sai na página do byte 29, como antes
    for i, raw in ((1, b"HIPERTENS\xc3O"), (2, b"AUTOLES\xe3O"), (5, b"N\xc7O")):
        assert out[i] == raw.decode(codec)


def test_o_fastdbf_e_o_dbfread_decidem_igual(tmp_path: Path, monkeypatch):
    """Fallback e checagem das 50 linhas usam o mesmo critério do caminho rápido."""
    rows = MISTURA + [(f"r{i:03d}".encode(), b"0") for i in range(60)]
    path = _text_dbf(tmp_path / "x.dbf", rows, 0x00)
    rapido = reader.read_dbf(path)["CNS"].to_list()
    monkeypatch.setattr(
        reader,
        "_read_dbf_fastdbf_ansi",
        lambda p: (_ for _ in ()).throw(RuntimeError("força o dbfread")),
    )
    lento = reader.read_dbf(path)["CNS"].to_list()
    assert lento == rapido
    assert lento[0] == "pré-exposição"


def test_checagem_das_50_linhas_aceita_utf8(tmp_path: Path, caplog):
    rows = MISTURA + [(f"r{i:03d}".encode(), b"0") for i in range(10)]
    path = _text_dbf(tmp_path / "x.dbf", rows, 0x00)
    with caplog.at_level(logging.WARNING, logger=reader.__name__):
        frame = reader.read_dbf(path)
    assert frame["CNS"][0] == "pré-exposição"
    assert not [r for r in caplog.records if "divergiu" in r.getMessage()]


def test_utf8_com_caractere_fora_do_conjunto_fica_na_pagina(tmp_path: Path):
    # ``Ǩ`` (U+01E8, C7 A8) e uma seta (E2 86 92): UTF-8 válido, mas não é português
    rows = [(b"N\xc7\xa8O", b"1"), (b"a \xe2\x86\x92 b", b"2")]
    path = _text_dbf(tmp_path / "x.dbf", rows, 0x00)
    out = reader.read_dbf(path)["CNS"].to_list()
    assert out == [b"N\xc7\xa8O".decode("latin1"), b"a \xe2\x86\x92 b".decode("latin1")]


def test_dupla_codificacao_fica_como_esta(tmp_path: Path):
    # UTF-8 de um texto que já era UTF-8 lido como latin1: ``Ã§Ã£`` → ``ç ã`` só uma vez
    dupla = "ç".encode().decode("latin1").encode("utf-8")  # C3 83 C2 A7
    path = _text_dbf(tmp_path / "x.dbf", [(b"A" + dupla, b"1")], 0x00)
    out = reader.read_dbf(path)["CNS"][0]
    assert out == "AÃ§"  # uma camada desfeita; a outra era do arquivo, não se adivinha


@pytest.mark.parametrize(
    "raw",
    [
        b"A\xc3\xaa",  # latin1 ``AÃª`` (Ã seguido de ª): coincide com UTF-8 de ``Aê``
        b"N\xc2\xba 1",  # latin1 ``NÂº 1``: coincide com UTF-8 de ``Nº 1``
    ],
)
def test_latin1_genuino_que_parece_utf8_vira_utf8(tmp_path: Path, raw):
    """Limitação documentada: uma maiúscula acentuada seguida de byte 0x80-0xBF.

    Em latin1 de verdade isso exigiria ``Ã`` ou ``Â`` seguido de símbolo ou
    controle, algo que nenhuma palavra portuguesa tem; nas 59 mil células de texto
    legível medidas fora do SINAN-UTF-8 nenhuma coincidiu.
    """
    path = _text_dbf(tmp_path / "x.dbf", [(raw, b"1")], 0x00)
    assert reader.read_dbf(path)["CNS"][0] == raw.decode("utf-8")


def test_palavras_latin1_em_portugues_nao_viram_utf8(tmp_path: Path):
    rows = [(w, b"1") for w in (b"A\xc7\xc3O", b"N\xc3O", b"CORA\xc7\xc3O", b"\xc1GUA")]
    path = _text_dbf(tmp_path / "x.dbf", rows, 0x00)
    assert reader.read_dbf(path)["CNS"].to_list() == [
        "AÇÃO",
        "NÃO",
        "CORAÇÃO",
        "ÁGUA",
    ]


def test_utf8_no_fim_do_campo_e_com_a0(tmp_path: Path):
    # ``á`` em UTF-8 é C3 A1; ``à`` é C3 A0 (o 0xA0 trocado pelo byte livre)
    rows = [(b"Par\xc3\xa0", b"1"), (b"Paran\xc3\xa1", b"2")]
    path = _text_dbf(tmp_path / "x.dbf", rows, 0x00)
    assert reader.read_dbf(path)["CNS"].to_list() == ["Parà", "Paraná"]


def test_utf8_de_texto_dos_regravado_fica_utf8(tmp_path: Path):
    # `HIPERTENS├O`: a `Ã` do latin1 vista como `├` do cp850 e gravada em UTF-8; o
    # código antigo o lia assim e a página do byte 29 o transformaria em `âcontrole`.
    texto = "HIPERTENS├O".encode()
    rows = [(texto, b"1"), ("AUTOLES├O ═".encode(), b"2")]
    path = _text_dbf(tmp_path / "x.dbf", rows, 0x00)
    assert reader.read_dbf(path)["CNS"].to_list() == ["HIPERTENS├O", "AUTOLES├O ═"]


def test_o_conjunto_do_utf8_e_a_regex_dizem_o_mesmo():
    import re

    regex = re.compile(reader._UTF8_CANDIDATE)  # noqa: SLF001
    for char in sorted(reader._UTF8_CHARS):  # noqa: SLF001
        raw = ("a" + char).encode("utf-8")
        assert regex.match(raw.decode("latin1")), char
    for fora in ("Ǩ", "→", "’", "\xa0"):
        raw = ("a" + fora).encode("utf-8")
        assert not regex.match(raw.decode("latin1")), fora
        assert reader._utf8_text(raw) is None  # noqa: SLF001
