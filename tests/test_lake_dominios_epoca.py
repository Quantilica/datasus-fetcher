"""Tabelas próprias (``quantilica_*``) e ``dominio-epocas``."""

from datetime import date

import pytest

pytest.importorskip("polars")
pytest.importorskip("quantilica.analytics.lake")

from quantilica.analytics.schema import DataContract  # noqa: E402

from datasus_fetcher import lake_dominios as ld  # noqa: E402


def _tabela(nome: str, linhas: list) -> ld.TabelaDominio:
    return ld.TabelaDominio(nome, "cnv", "p.zip!x.cnv", "rotulo", linhas)


def _proprias(sistema: str, arquivo: str, tabelas: list) -> dict:
    pacote = ld.pacotes()[sistema, arquivo.lower()]
    return {t.tabela: t for t in ld.tabelas_proprias(pacote, tabelas)}


def _rotulos(t: ld.TabelaDominio) -> dict:
    return {codigo: rotulo for codigo, rotulo, *_ in t.linhas}


def test_numero_de_filhos_e_momento_do_obito_no_pacote_vigente_do_sim() -> None:
    tabelas = _proprias("sim", "OBITOS_CID10_TAB", [])
    assert sorted(tabelas) == ["quantilica_momento_obito", "quantilica_numfilh"]
    filhos = _rotulos(tabelas["quantilica_numfilh"])
    assert (filhos["00"], filhos["01"], filhos["02"]) == (
        "Nenhum filho",
        "1 filho",
        "2 filhos",
    )
    assert (filhos["20"], filhos["21"], filhos["50"]) == (
        "20 filhos",
        "21 e +",
        "21 e +",
    )
    assert filhos["99"] == "Ignorado"
    assert not {"0", "1", "51", "98"} & set(filhos)
    momento = _rotulos(tabelas["quantilica_momento_obito"])
    assert sorted(momento) == [str(n) for n in range(1, 10)]
    for t in tabelas.values():
        assert t.origem.startswith("tabela própria Quantilica: ")


def test_ocupacao_da_cid9_completa_o_cnv_com_a_tabocup() -> None:
    (tabela,) = _proprias("sim", "OBITOS_CID9_TAB", []).values()
    assert tabela.tabela == "quantilica_ocupacao"
    assert tabela.origem.startswith("tabela própria Quantilica: ")
    rotulos = _rotulos(tabela)
    assert len(rotulos) == len(tabela.linhas) == 379
    assert all(len(codigo) == 3 for codigo in rotulos)
    assert rotulos["000"] == "Ignorado"
    assert [c for c, r in rotulos.items() if r == "Ignorado"] == ["000"]
    assert rotulos["008"] == "Dona-de-casa"
    assert rotulos["310"] == "Funcionario publico sem especificacao e afins"
    # desmentido pela idade dos falecidos: fica sem rótulo
    assert not {"001", "540", "634", "703", "971"} & set(rotulos)


def test_gestao_estadual_sobre_a_municbr_do_sia() -> None:
    municbr = _tabela(
        "municbr",
        [
            ("350000", "Município ignorado - SP", 1, 0, True),
            ("355030", "São Paulo", 2, 0, False),
        ],
    )
    (gestao,) = _proprias("sia", "TAB_SIA", [municbr]).values()
    rotulos = _rotulos(gestao)
    assert gestao.tabela == "quantilica_gestao"
    assert rotulos["350000"] == "Gestão estadual - São Paulo"
    assert rotulos["355030"] == "São Paulo"
    assert sum(r.startswith("Gestão estadual") for r in rotulos.values()) == 27
    # sem a municbr do pacote, ou noutro pacote, não há tabela
    assert _proprias("sia", "TAB_SIA", []) == {}
    assert _proprias("sia", "TAB_SIA_200308-200712", [municbr]) == {}


def test_saida_de_2008_a_2010_e_a_oficial_sem_os_codigos_de_doacao() -> None:
    oficial = _tabela(
        "saidaperm",
        [
            ("23", "Permanência por impossibilidade sócio-familiar", 1, 0, False),
            ("24", "Permanência proc doação órg, tec, cél-doador vivo", 2, 0, False),
            ("25", "Permanência proc doação órg, tec, cél-doador morto", 3, 0, False),
            ("26", "Permanência por mudança de procedimento", 4, 0, False),
        ],
    )
    (propria,) = _proprias("sih", "TAB_SIH", [oficial]).values()
    assert propria.tabela == "quantilica_saidaperm"
    assert propria.linhas == [oficial.linhas[0], oficial.linhas[3]]
    assert propria.origem.startswith("tabela própria Quantilica: ")
    assert oficial.origem in propria.origem
    pacote = ld.pacotes()["sih", "tab_sih"]
    quadro = ld.frame_dominio([propria], pacote)
    assert quadro["data_fim_vigencia"].unique().to_list() == [date(2010, 12, 31)]
    assert ld.frame_dominio([oficial], pacote)["data_fim_vigencia"].is_null().all()
    # sem a oficial no pacote, ou noutro pacote, não há tabela
    assert _proprias("sih", "TAB_SIH", []) == {}
    assert _proprias("sih", "TAB_SIH_199201-199712", [oficial]) == {}


def test_saida_do_cih_e_a_do_pacote_sem_os_codigos_de_doacao() -> None:
    oficial = _tabela(
        "saidaperm",
        [
            ("23", "Permanência por impossibilidade sócio-familiar", 1, 0, False),
            ("24", "Permanência proc doação órg, tec, cél-doador vivo", 2, 0, False),
            ("25", "Permanência proc doação órg, tec, cél-doador morto", 3, 0, False),
        ],
    )
    (propria,) = _proprias("cih", "TAB_CIH", [oficial]).values()
    assert propria.tabela == "quantilica_saidaperm"
    assert propria.linhas == [oficial.linhas[0]]
    assert propria.origem.startswith("tabela própria Quantilica: ")
    assert oficial.origem in propria.origem
    pacote = ld.pacotes()["cih", "tab_cih"]
    quadro = ld.frame_dominio([propria], pacote)
    assert quadro["data_fim_vigencia"].unique().to_list() == [pacote.fim]


def test_proprias_vao_para_o_dominio_do_sistema() -> None:
    destino = ld.escolher_destino(ld.pacotes()["sim", "obitos_cid10_tab"], [])
    nomes = [t.tabela for t in destino.por_dataset["dominio-sim"]]
    assert nomes == ["quantilica_numfilh", "quantilica_momento_obito"]


EPOCAS = """[dataset]
id = "sintetico"
[[coluna]]
nome = "c"
nome_na_fonte = ["C"]
tipo = "string"
dominios_por_epoca = [{dominio = "dominio-sih/carint", desde = "2000", ate = "2007"}, \
{dominio = "dominio-sih/caratend", desde = "2008"}]
[[coluna]]
nome = "fixa"
tipo = "string"
dominio = "dominio-comum/sexo"
"""


def test_dominio_epocas_de_contrato_sintetico() -> None:
    contrato = DataContract.from_toml(EPOCAS)
    quadro = ld.frame_epocas(
        [("sintetico", contrato)], {("dominio-sih", "carint"): "rotulo"}
    )
    assert dict(quadro.schema) == ld.SCHEMA_EPOCAS
    assert quadro.select(
        "coluna", "dominio_tabela", "tipo_tabela", "desde", "ate"
    ).rows() == [
        ("c", "carint", "rotulo", "2000", "2007"),
        ("c", "caratend", None, "2008", None),
    ]
    # coluna por época não entra no dominio-colunas
    assert ld.frame_colunas([("sintetico", contrato)])["coluna"].to_list() == ["fixa"]
    assert ld.frame_epocas([]).height == 0
    assert ld.EPOCAS in ld.DATASETS and ld.EPOCAS not in ld.DATASETS_DE_PACOTE
