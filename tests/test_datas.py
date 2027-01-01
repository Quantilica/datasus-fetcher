"""Datas do DATASUS em formatos além de AAAAMMDD (todas viram ``pl.Date``).

Fixtures: arquivos reais do FTP do DATASUS — RESP (AM, 2015), SIA-PS (BA, 2012-12)
e SISPRENATAL (AL, 2012-01).
"""

import datetime as dt
from pathlib import Path

import pytest

pl = pytest.importorskip("polars")
dbfread = pytest.importorskip("dbfread")

from datasus_fetcher import reader  # noqa: E402

from ._conformar import conformar  # noqa: E402

FIXTURES = Path(__file__).parent / "fixtures"


def _frame(**cols):
    return pl.DataFrame({k: pl.Series(v, dtype=pl.String) for k, v in cols.items()})


def test_competencia_aaaamm_vira_primeiro_dia_do_mes():
    df = reader.read_dbc(FIXTURES / "PSBA1212.dbc", dataset="sia-ps")
    assert df.schema["dt_process"] == pl.String  # o contrato é que converte
    out, _ = conformar(df, "sia-ps", limpar=False)
    assert out.schema["competencia_processamento"] == pl.Date
    assert set(out["competencia_atendimento"].to_list()) == {
        dt.date(2012, 11, 1),
        dt.date(2012, 12, 1),
    }


def test_sisprenatal_competencia():
    df = reader.read_dbc(FIXTURES / "PNAL1201.dbc", dataset="sisprenatal-pn")
    out, _ = conformar(df, "sisprenatal-pn", limpar=False)
    assert out["data_atendimento"].to_list() == [dt.date(2012, 1, 1)] * df.height


def test_resp_ddmmaaaa():
    df = reader.read_dbc(FIXTURES / "RESPAM15.dbc", dataset="resp")
    out, _ = conformar(df, "resp", limpar=False)
    assert out.schema["data_nascimento"] == pl.Date
    assert dt.date(2018, 5, 2) in out["data_nascimento"].to_list()  # "02052018"


def test_sih_antigo_aammdd():
    out, nulos = conformar(
        _frame(DT_INTER=["920826", "20120105"], DT_SAIDA=["920901", None]),
        "sih-rd",
    )
    assert out["data_internacao"].to_list() == [
        dt.date(1992, 8, 26),
        dt.date(2012, 1, 5),
    ]
    assert out["data_saida"].to_list() == [dt.date(1992, 9, 1), None]
    assert nulos == {}


def test_sih_nascimento_e_autorizacao_do_gestor_por_era():
    out, _ = conformar(
        _frame(
            NASC=["231102", "19840105", "000000"],
            GESTOR_DT=["19990131", "05022004", "00000000"],
        ),
        "sih-rd",
    )
    # AAMMDD antigo: século 19 (``pivo_ano = 1``); ``000000`` não é data.
    assert out["data_nascimento"].to_list() == [
        dt.date(1923, 11, 2),
        dt.date(1984, 1, 5),
        None,
    ]
    # aaaammdd e ddmmaaaa na mesma coluna; ``00000000`` é a sentinela declarada
    assert out["data_autorizacao_gestor"].to_list() == [
        dt.date(1999, 1, 31),
        dt.date(2004, 2, 5),
        None,
    ]


def test_sih_nascimento_aammdd_ganha_o_seculo_pela_saida_e_pela_idade():
    casos = [
        # (NASC, DT_SAIDA, COD_IDADE, IDADE, esperado)
        ("231102", "920901", "4", "68", dt.date(1923, 11, 2)),
        ("990310", "920901", "4", "93", dt.date(1899, 3, 10)),  # a idade confirma
        ("921130", "920901", "4", "99", dt.date(1892, 11, 30)),  # 98 ou 99: um de folga
        ("990310", "920901", "4", "40", None),  # impossível e sem confirmação
        ("990310", "920901", "0", "00", None),
        # recém-nascido com a idade errada na fonte: a data está certa
        ("920830", "920901", "4", "99", dt.date(1992, 8, 30)),
        ("000000", "920901", "4", "50", None),
        ("920900", "920901", "2", "05", None),
        ("990310", None, "4", "93", dt.date(1999, 3, 10)),  # sem saída, não há como ver
        ("19770900", "19980105", "4", "20", None),  # parcial: só o texto
        ("19770912", "19980105", "4", "20", dt.date(1977, 9, 12)),
    ]
    nasc, saida, cod, valor, esperado = zip(*casos, strict=True)
    out, _ = conformar(
        _frame(NASC=nasc, DT_SAIDA=saida, COD_IDADE=cod, IDADE=valor), "sih-rd"
    )
    assert out["data_nascimento"].to_list() == list(esperado)
    assert out["texto_data_nascimento"].to_list() == list(nasc)


def test_data_invalida_vira_nulo_e_nao_recusa():
    out, nulos = conformar(
        _frame(DT_INTER=["20121345", "20220103", "20220231"]), "sih-rd"
    )
    assert out["data_internacao"].to_list() == [None, dt.date(2022, 1, 3), None]
    assert nulos == {"data_internacao": 2}


def test_data_fora_da_faixa_vira_nulo():
    # mínima 1975 nos eventos; máxima = geração do arquivo (``@20120131``)
    out, nulos = conformar(
        _frame(DT_INTER=["19741231", "19750101", "20120131", "20120201"]),
        "sih-rd",
        bruto="sih-rd_201201-ac@20120131.dbc",
    )
    assert out["data_internacao"].to_list() == [
        None,
        dt.date(1975, 1, 1),
        dt.date(2012, 1, 31),
        None,
    ]
    assert nulos == {"data_internacao": 2}


def test_campo_d_so_com_asteriscos_vira_nulo(tmp_path: Path):
    """SINAN: ``********`` num campo D; o fastdbf e o dbfread recusavam o arquivo."""
    header_len = 32 + 2 * 32 + 1
    record_len = 1 + 4 + 8
    head = bytearray(32)
    head[0] = 3
    head[4:8] = (2).to_bytes(4, "little")
    head[8:10] = header_len.to_bytes(2, "little")
    head[10:12] = record_len.to_bytes(2, "little")

    def field(name: bytes, ftype: bytes, length: int) -> bytes:
        desc = bytearray(32)
        desc[: len(name)] = name
        desc[11] = ftype[0]
        desc[16] = length
        return bytes(desc)

    data = (
        bytes(head)
        + field(b"ID", b"C", 4)
        + field(b"DT_DIAG", b"D", 8)
        + b"\r"
        + b" 0001********"
        + b" 000220070115"
        + b"\x1a"
    )
    src = tmp_path / "sinan.dbf"
    src.write_bytes(data)

    df = reader.read_dbf(src)

    assert df["DT_DIAG"].to_list() == [None, dt.date(2007, 1, 15)]


def test_decimal_alem_da_precisao_declarada_alarga_a_precisao():
    """SINAN-SRC: "3415.0" num N(6,3) cabe no campo, mas não em decimal(6,3)."""
    campo = reader.DbfField("PESO", "N", 6, 3)
    df = reader._exact_decimals(  # noqa: SLF001
        pl.DataFrame({"PESO": [3415.0, 1.25]}), [campo]
    )
    assert df.schema["PESO"] == pl.Decimal(38, 3)
    assert [str(v) for v in df["PESO"].to_list()] == ["3415.000", "1.250"]


def test_dd_mm_aaaa_com_barras():
    # DT_NASC do SIA-PO
    out, _ = conformar(_frame(DT_NASC=["29/05/1960", None]), "po")
    assert out["data_nascimento"].to_list() == [dt.date(1960, 5, 29), None]


def test_inteiro_so_com_letras_vira_nulo():
    out = reader.wrangle_datasus(
        _frame(ANO=["2000", "EA", "..", "1998."]), dataset="sinan-deng"
    )
    # sem dígito é lixo e vira nulo; o ponto final solto sai
    assert out["ano_dengue_anterior"].to_list() == [2000, None, None, 1998]


def test_inteiro_em_outro_formato_vira_nulo_sem_erro():
    out = reader.wrangle_datasus(_frame(ANO=["2000", "20o0"]), dataset="sinan-deng")
    assert out["ano_dengue_anterior"].to_list() == [2000, None]


def test_texto_nao_numerico_no_inteiro_do_contrato_vira_nulo():
    out, nulos = conformar(_frame(DIAS_PERM=["4", "4a", " "]), "sih-rd")
    assert out["dias_permanencia"].to_list() == [4, None, None]
    assert nulos == {"dias_permanencia": 1}


def test_campo_d_cortado_vira_nulo_e_numero_com_aspas_e_lido():
    cls = reader._datasus_field_parser(dbfread)
    parser = cls.__new__(cls)  # sem tabela: parseD/parseN não a usam
    assert parser.parseD(None, b"03/03/20") is None
    assert parser.parseD(None, b"12/1/200") is None
    assert parser.parseD(None, b"-0010101") is None
    assert parser.parseD(None, b"42664   ") == dt.date(2016, 10, 21)
    with pytest.raises(ValueError):
        parser.parseD(None, b"2008AB01")
    assert parser.parseN(None, b'"14.35') == 14.35
    assert parser.parseN(None, b"$   6.12") == 6.12
    assert parser.parseN(None, b"\xa0 6.50") == 6.5
    assert parser.parseN(None, b"E") is None
    with pytest.raises(ValueError):
        parser.parseN(None, b"14x35")


def test_zero_em_coluna_de_data_numerica_vira_nulo():
    df = pl.DataFrame({"DT_DIGITA": [0, 20240105]})
    out, nulos = conformar(df, "sinan-sdta")
    assert out["data_digitacao"].to_list() == [None, dt.date(2024, 1, 5)]
    assert nulos == {"data_digitacao": 1}


def test_colunas_com_nome_de_particao_no_sinan():
    df = _frame(UF=["TO", None], ANO=["01", "99"], DENGUE=["1", "1"])
    out = reader.wrangle_datasus(df, dataset="sinan-deng")
    assert out.columns == ["uf_hospital", "ano_dengue_anterior", "dengue"]
    assert out["uf_hospital"].to_list() == ["TO", None]
    assert out["ano_dengue_anterior"].to_list() == [2001, 1999]
    # Nos outros agravos só a UF muda; fora do SINAN nada muda.
    assert reader.wrangle_datasus(_frame(UF=["33"]), dataset="sinan-chik").columns == [
        "uf_hospital"
    ]
    out = reader.wrangle_datasus(_frame(ANO=["2012"]), dataset="sih-er")
    assert out["ano"].to_list() == ["2012"]  # o contrato é que converte


def test_ano_dengue_anterior_fora_da_faixa_vira_nulo():
    df = _frame(
        ANO=["01", "11", "1998", "1", "200", "1975", "2003", "99"],
        NU_ANO=["2002"] * 7 + [None],
    )
    out = reader.wrangle_datasus(df, dataset="sinan-deng")
    # 2011 e 2003 passam do ano da notificação; 1, 200 e 1975 são antes de 1981.
    assert out["ano_dengue_anterior"].to_list() == [
        2001,
        None,
        1998,
        None,
        None,
        None,
        None,
        1999,
    ]
