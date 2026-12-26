"""Idade derivada: regra por sistema, casos de borda e coerência com os contratos."""

from __future__ import annotations

import datetime as dt
from importlib.resources import files

import polars as pl
import pytest

from datasus_fetcher import idade
from datasus_fetcher.constants import DATAS_DERIVADAS
from datasus_fetcher.lake_contratos import contrato
from datasus_fetcher.reader import wrangle_datasus

from ._conformar import conformar


def _quadro(**colunas):
    return pl.DataFrame({k: pl.Series(v, dtype=pl.String) for k, v in colunas.items()})


def _idades(dataset, **colunas):
    out = idade.derivar_idade(_quadro(**colunas), dataset)
    return list(
        zip(
            out["IDADE_UNIDADE"].to_list(),
            out["IDADE_QUANTIDADE"].to_list(),
            out["IDADE_ANOS"].to_list(),
            strict=True,
        )
    )


def test_sim_prefixo_e_a_unidade():
    # 0 minutos, 1 horas, 2 dias, 3 meses, 4 anos, 5 = 100 + valor (o dado e o
    # IDADE.CNV, não o PDF Estrutura_do_SIM_2025)
    entrada = ["030", "112", "215", "309", "487", "512", " 487 "]
    assert _idades("sim-do-cid10", IDADE=entrada) == [
        ("minutos", 30, 0),
        ("horas", 12, 0),
        ("dias", 15, 0),
        ("meses", 9, 0),
        ("anos", 87, 87),
        ("anos", 112, 112),
        ("anos", 87, 87),
    ]


def test_sim_ignorada_e_impossivel_viram_nulo():
    nulo = (None, None, None)
    entrada = ["000", "999", "400", "060", "124", "231", "312", "531", "4", "ab", None]
    assert _idades("sim-do-cid10", IDADE=entrada) == [nulo] * len(entrada)


def test_sim_bordas_validas():
    entrada = ["001", "059", "100", "123", "230", "311"]
    assert _idades("sim-do-cid09", IDADE=entrada) == [
        ("minutos", 1, 0),
        ("minutos", 59, 0),
        ("horas", 0, 0),
        ("horas", 23, 0),
        ("dias", 30, 0),
        ("meses", 11, 0),
    ]


def test_sinan_quatro_digitos_e_letra_do_arquivo_antigo():
    assert _idades(
        "sinan-deng", NU_IDADE_N=["4037", "1005", "3011", "3012", "0010", "5001", None]
    ) == [
        ("anos", 37, 37),
        ("horas", 5, 0),
        ("meses", 11, 0),
        (None, None, None),  # 12 meses
        (None, None, None),  # unidade 0
        (None, None, None),  # unidade 5 não existe no SINAN
        (None, None, None),
    ]
    assert _idades("sinan-deng", NU_IDADE=["A046", "M003", "d010", "A000", ""]) == [
        ("anos", 46, 46),
        ("meses", 3, 0),
        ("dias", 10, 0),
        (None, None, None),
        (None, None, None),
    ]


def test_sinan_usa_o_campo_antigo_onde_o_novo_e_ignorado():
    assert _idades(
        "sinan-deng", NU_IDADE_N=["4037", None], NU_IDADE=["A010", "A020"]
    ) == [
        ("anos", 37, 37),
        ("anos", 20, 20),
    ]


def test_sinan_sem_campo_de_idade_nao_acrescenta_colunas():
    assert idade.derivar_idade(_quadro(NU_IDADE_N=["4037"]), "sinan-espo").columns == [
        "NU_IDADE_N"
    ]
    assert idade.derivar_idade(_quadro(OUTRO=["1"]), "sinan-deng").columns == ["OUTRO"]


def test_sih_unidade_e_quantidade_em_campos_separados():
    # IDADEDET.CNV: 2 dias, 3 meses, 4 anos, 5 = 100 anos ou mais; 0 e 9 ignorada
    out = idade.derivar_idade(
        _quadro(
            COD_IDADE=["4", "3", "2", "5", "0", "9", None, "4", "4"],
            IDADE=["35", "11", "5", "15", "0", "1", "1", "0", "100"],
        ),
        "sih-rd",
    )
    assert list(zip(out["IDADE_UNIDADE"], out["IDADE_ANOS"], strict=True)) == [
        ("anos", 35),
        ("meses", 0),
        ("dias", 0),
        ("anos", 115),
        (None, None),
        (None, None),
        (None, None),
        (None, None),  # unidade 4 com quantidade 0
        (None, None),  # 100 anos na unidade 4 não existe: é a unidade 5
    ]


def test_sih_idade_quantidade_continua_o_campo_cru():
    # no SIH o contrato já tem ``idade_quantidade`` (renomeada de ``idade_valor``)
    out = idade.derivar_idade(_quadro(COD_IDADE=["5"], IDADE=["15"]), "sih-rd")
    assert out.columns == ["COD_IDADE", "IDADE", "IDADE_UNIDADE", "IDADE_ANOS"]
    assert out["IDADE"].to_list() == ["15"]
    assert out["IDADE_ANOS"].to_list() == [115]


@pytest.mark.parametrize(
    ("dataset", "campos"),
    [
        ("sia-am", ("AP_COIDADE", "AP_NUIDADE")),
        ("sia-ar", ("AP_COIDADE", "AP_NUIDADE")),
        ("sia-ps", ("TPIDADEPAC", "IDADEPAC")),
        ("sia-sad", ("TPIDADEPAC", "IDADEPAC")),
        ("ciha", ("COD_IDADE", "IDADE")),
        ("cih-cr", ("COD_IDADE", "IDADE")),
    ],
)
def test_sia_cih_e_ciha_seguem_a_regra_do_sih(dataset, campos):
    saida = _idades(
        dataset,
        **{campos[0]: ["4", "3", "5", None], campos[1]: ["65", "08", "12", "1"]},
    )
    assert saida == [
        ("anos", 65, 65),
        ("meses", 8, 0),
        ("anos", 112, 112),
        (None, None, None),
    ]


@pytest.mark.parametrize("dataset", ["sia-pa", "po"])
def test_so_anos_999_e_998_sao_ignorada(dataset):
    campo = "PA_IDADE" if dataset == "sia-pa" else "IDADE"
    out = idade.derivar_idade(
        _quadro(**{campo: ["000", "045", "130", "131", "999", "998", None, "4a"]}),
        dataset,
    )
    assert out.columns == [campo, "IDADE_ANOS"]
    assert out["IDADE_ANOS"].to_list() == [0, 45, 130, None, None, None, None, None]


def test_dataset_que_nao_codifica_idade_nao_muda():
    quadro = _quadro(IDADE=["487"])
    assert idade.derivar_idade(quadro, "sinasc-dn").equals(quadro)
    assert idade.derivar_idade(quadro, None).equals(quadro)


def test_idade_chega_ao_lake_tipada():
    bruto = _quadro(IDADE=["487", "999", "210"], SEXO=["M", "F", "I"])
    out, nulos = conformar(bruto, "sim-do-cid10")
    assert out.schema["idade_unidade"] == pl.String
    assert out.schema["idade_quantidade"] == pl.Int32
    assert out.schema["idade_anos"] == pl.Int32
    assert out["idade_unidade"].to_list() == ["anos", None, "dias"]
    assert out["idade_anos"].to_list() == [87, None, 0]
    assert out["codigo_idade"].to_list() == ["487", "999", "210"]  # o original fica
    assert nulos == {}


def test_sia_pa_so_recebe_idade_anos():
    out, _ = conformar(_quadro(PA_IDADE=["045", "999"]), "sia-pa")
    assert "idade_anos" in out.columns
    assert "idade_unidade" not in out.columns
    assert out["idade_anos"].to_list() == [45, None]
    assert out["idade_paciente_texto"].to_list() == ["045", "999"]


# --- coerência entre o leitor e os contratos -----------------------------------------


def _todos() -> list[str]:
    pasta = files("datasus_fetcher").joinpath("contratos")
    return sorted(
        p.name.removesuffix(".columns.toml")
        for p in pasta.iterdir()
        if p.name.endswith(".columns.toml")
    )


@pytest.mark.parametrize("dataset", _todos())
def test_colunas_derivadas_do_leitor_batem_com_o_contrato(dataset):
    c = contrato(dataset)
    derivadas = {
        f.nome_na_fonte[0].upper(): f
        for f in c.fields
        if f.derivada and f.nome_na_fonte
    }
    esperado = set(idade.colunas_derivadas(dataset)) | set(
        DATAS_DERIVADAS.get(dataset, {}).values()
    )
    assert set(derivadas) == esperado
    for f in derivadas.values():
        assert f.derivada_de, f.name


@pytest.mark.parametrize("dataset", _todos())
def test_contrato_nunca_recusa_e_declara_faixa_nas_datas(dataset):
    c = contrato(dataset)
    assert c.max_invalid_frac == 1.0
    for f in c.fields:
        if f.tipo == "date":
            assert f.data_minima in ("1850-01-01", "1975-01-01"), f.name
            fim = f.data_maxima
            assert fim in (None, "geracao"), f.name
            if "nascimento" in f.name:
                assert f.data_minima == "1850-01-01"
            if fim is None:
                assert any(
                    p in f.name
                    for p in ("fim", "final", "vencim", "validade", "provavel")
                )


def test_data_derivada_do_sim_fica_nula_quando_parcial():
    bruto = _quadro(DTOBITO=["31122004", "00001996", "1996", "15062004"])
    out, _ = conformar(bruto, "sim-do-cid10", bruto="x@20260101.dbc")
    assert out["texto_data_obito"].to_list() == [
        "31122004",
        "00001996",
        "1996",
        "15062004",
    ]
    assert out["data_obito"].to_list() == [
        dt.date(2004, 12, 31),
        None,
        None,
        dt.date(2004, 6, 15),
    ]


def test_data_motivo_saida_aceita_8_e_6_digitos_e_ignora_codigos():
    bruto = _quadro(DT_MOTCOB=["20200131", "260930", "F2", "E145", "00000000", None])
    out, nulos = conformar(bruto, "sia-ps", bruto="sia-ps_202610-ba@20261015.dbc")
    assert out["texto_data_motivo_saida"].to_list() == [
        "20200131", "260930", "F2", "E145", "00000000", None,
    ]  # fmt: skip
    assert out["data_motivo_saida"].to_list() == [
        dt.date(2020, 1, 31),
        dt.date(2026, 9, 30),
        None,
        None,
        None,
        None,
    ]
    assert nulos == {"data_motivo_saida": 2}


def test_wrangle_nao_gera_colunas_derivadas_de_data_fora_da_tabela():
    out = wrangle_datasus(_quadro(DTOBITO=["31122004"]), dataset="sih-rd")
    assert out.columns == ["dtobito"]
