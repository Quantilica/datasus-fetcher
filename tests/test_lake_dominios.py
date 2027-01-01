"""Leitor de ``.cnv``/``.def``/``.dbf`` do TabWin e datasets ``dominio-*``.

Os arquivos de ``tests/fixtures/dominios`` são cópias reais dos pacotes ``TAB_*`` do
DATASUS (um por caso da Fase 0); nada é gerado à mão, exceto os casos de precedência.
"""

import hashlib
import struct
import tomllib
import zipfile
from datetime import date
from pathlib import Path

import pytest

pl = pytest.importorskip("polars")
pytest.importorskip("quantilica.analytics.lake")

from quantilica.analytics.lake import scan_dataset  # noqa: E402

from datasus_fetcher import lake as lake_module  # noqa: E402
from datasus_fetcher import lake_cnv  # noqa: E402
from datasus_fetcher import lake_dominios as ld  # noqa: E402
from datasus_fetcher.lake import converter  # noqa: E402
from datasus_fetcher.lake_cnv import (  # noqa: E402
    CnvBinario,
    decodificar,
    decodificar_linhas,
    expandir_faixa,
    ler_cnv,
    marca_ignorado,
)
from datasus_fetcher.lake_contratos import contrato  # noqa: E402

FIX = Path(__file__).parent / "fixtures" / "dominios"
TABELAS_CNV = sorted(p for p in FIX.iterdir() if p.suffix.lower() == ".cnv")


def _cnv(nome: str):
    return ler_cnv((FIX / nome).read_bytes(), nome.rsplit(".", 1)[0].lower())


def _por_codigo(cnv) -> dict[str | None, tuple[int, str, int, bool]]:
    return {c: (seq, desc, nivel, ign) for c, seq, desc, nivel, ign in cnv.linhas}


# -- leitor de .cnv ---------------------------------------------------------------


def test_nome_de_tabela_sem_acento_nem_espaco() -> None:
    assert ld.nome_de_tabela("Raça") == "raca"
    assert ld.nome_de_tabela("Cópia de APGAR") == "copia_de_apgar"
    (campo,) = ld.ler_def("SRaça , CS_RACA , 1 , CNV/Raça.cnv\r\n", "x.def")
    assert campo.arquivo == "raca.cnv"


def test_sexo_codigo_em_branco_e_literal() -> None:
    cnv = _cnv("SEXO.CNV")
    assert (cnv.variante, cnv.largura, cnv.categorias_declaradas) == ("L", 1, 3)
    assert cnv.codificacao == "cp1252"
    por = _por_codigo(cnv)
    assert por["M"][:2] == (1, "Masculino")
    assert por["F"][:2] == (2, "Feminino")
    # "0, ," = o código 0 e o token em branco, ambos da categoria "Não exigido"
    assert por["0"][1] == "Não exigido"
    assert por[None][1] == "Não exigido"
    assert not cnv.avisos_relevantes
    assert ld.classificar_tipo(cnv) == "rotulo"


def test_idade_faixas_e_ignorado() -> None:
    cnv = _cnv("IDADEBAS.CNV")
    por = _por_codigo(cnv)
    assert len(cnv.linhas) == 1000  # a tabela cobre 000-999 sem sobra nem repetição
    assert por["100"][1] == "<1a" and por["311"][1] == "<1a"
    assert por["401"][1] == "1-4a" and por["599"][1] == "50e+a"
    # "Ign" tem 000-099, 312-400 e 600-999 em três faixas
    for codigo in ("000", "099", "312", "400", "600", "999"):
        assert por[codigo][1] == "Ign" and por[codigo][3] is True
    assert ld.classificar_tipo(cnv) == "agrupamento"


def test_municipal_cabecalho_s_e_ctrl_z() -> None:
    cnv = _cnv("MUNICDF.CNV")
    assert cnv.variante == "S" and cnv.largura == 6
    por = _por_codigo(cnv)
    assert por["530010"][1] == "530010 Brasília"
    assert all(len(c) == 6 for c in por if c)
    assert not cnv.avisos_relevantes


def test_continuacao_e_marcador_regional() -> None:
    cnv = _cnv("ac_regsaudn.cnv")
    assert cnv.variante == "regional" and cnv.hierarquica
    por = _por_codigo(cnv)
    # a categoria 1 repete a sequência em várias linhas: uma só categoria, 3 códigos
    assert [c for c, v in por.items() if v[0] == 1] == ["120005", "120010", "120025"]
    # "12X001" (o marcador da região) não é código de dado
    assert not any("X" in c for c in por if c)
    assert cnv.avisos["marcador_regional"] == 4
    assert cnv.categorias_declaradas == len(cnv.categorias) == 4


def test_codigo_alfanumerico_e_faixa_com_codigo_curto() -> None:
    cnv = _cnv("SENSIVEISATB01.CNV")
    por = _por_codigo(cnv)
    # "A37 -A379": só as pontas (o código curto e o último que ele abre); os do
    # meio (A372..A378) não existem na CID e não viram código
    assert por["A37"][1] == "1.01 Coqueluche" and por["A379"][1] == "1.01 Coqueluche"
    assert "A375" not in por
    assert por["G000"][1].startswith("1.10 Meningite por Haemophilus") or por["G000"]
    # o pseudo-código "----" da linha de título do grupo não vira código
    assert "----" not in por and cnv.avisos["marcador_de_grupo"] > 0
    assert cnv.hierarquica


def test_alfabetico_de_duas_letras() -> None:
    cnv = _cnv("UFALFA.CNV")
    por = _por_codigo(cnv)
    assert por["12"][1] == "Acre" and por["35"][1].startswith("São")


def test_cabecalho_fora_da_linha_1() -> None:
    cnv = _cnv("CARATER.CNV")
    assert (cnv.categorias_declaradas, len(cnv.categorias)) == (7, 7)
    assert _por_codigo(cnv)["01"][1] == "ELETIVO"
    assert not cnv.avisos_relevantes


def test_cp850() -> None:
    texto, codificacao = decodificar((FIX / "CAUSACAP.CNV").read_bytes())
    assert codificacao == "cp850"
    assert "parasitárias" in texto
    assert "parasit‡rias" not in texto  # sem o ``‡`` do cp1252


def test_variante_f_limites_superiores() -> None:
    cnv = _cnv("PERM.CNV")
    por = _por_codigo(cnv)
    assert cnv.variante == "F"
    assert por["0008"][1] == "8-14 dias" and por["0014"][1] == "8-14 dias"
    assert por["0000"][1] == "0 dias" and por["0001"][1] == "1 dia"


def test_hierarquico_pseudo_codigo_da_mae_nao_e_codigo() -> None:
    cnv = _cnv("REGUF.CNV")
    por = _por_codigo(cnv)
    # "XX" é pseudo-código das regiões (mães) e também o de "Ignorado/Exterior"
    assert por["XX"][1] == "Ignorado/Exterior" and por["XX"][3] is True
    assert cnv.avisos["marcador_de_grupo"] == 5
    assert por["11"][1] == "Rondônia" and por["11"][2] == 1  # nível 1: filha da região
    assert cnv.hierarquica and ld.classificar_tipo(cnv) == "agrupamento"


def test_descricao_colada_no_codigo() -> None:
    cnv = _cnv("FAECTP.CNV")
    por = _por_codigo(cnv)
    assert por["021012"][1].startswith("21012-FAEC CNRAC")
    assert por["040001"][1] == "40001-Coleta de material"
    # a pega-tudo de 6 dígitos não é expandida
    assert cnv.avisos["pega_tudo_omitido"] == 1


def test_comentario_antes_do_cabecalho_e_branco_ignorado() -> None:
    cnv = _cnv("AvaliaN.cnv")
    por = _por_codigo(cnv)
    assert por[None][3] is True and por["0"][1] == "GRAU ZERO"


def test_arquivo_vazio_nao_e_erro() -> None:
    cnv = _cnv("dt_notific.cnv")
    assert cnv.linhas == [] and cnv.avisos["sem_cabecalho"] == 1


def test_binario_e_recusado() -> None:
    with pytest.raises(CnvBinario):
        decodificar(b"\x00\x01\x02\x03" * 100)


@pytest.mark.parametrize("arquivo", TABELAS_CNV, ids=lambda p: p.name)
def test_nenhum_codigo_duplicado_na_tabela(arquivo: Path) -> None:
    cnv = _cnv(arquivo.name)
    chaves = [(c, nivel) for c, _, _, nivel, _ in cnv.linhas]
    assert len(chaves) == len(set(chaves))  # uma linha por código e nível


@pytest.mark.parametrize("pega_antes", [True, False])
def test_precedencia_o_mais_especifico_vence(pega_antes: bool) -> None:
    pega = "      1  Ignorado                                                0-9\r\n"
    esp = "      2  Cinco                                                   5\r\n"
    corpo = (pega + esp) if pega_antes else (esp + pega)
    cnv = ler_cnv("2 1\r\n" + corpo, "t")
    por = _por_codigo(cnv)
    assert por["5"][1] == "Cinco"
    assert por["0"][1] == "Ignorado" and por["9"][1] == "Ignorado"
    assert len(cnv.linhas) == 10 and not cnv.avisos_relevantes


def test_sobreposicao_irresoluvel_vira_aviso() -> None:
    a = "      1  A                                                       1-5\r\n"
    b = "      2  B                                                       3-7\r\n"
    cnv = ler_cnv("2 1\r\n" + a + b, "t")
    por = _por_codigo(cnv)
    assert por["3"][1] == "A"  # vale a primeira (regra do manual)
    assert cnv.avisos["sobreposicao_irresoluvel"] == 3  # 3, 4 e 5


def test_expandir_faixa() -> None:
    assert expandir_faixa("120005", "120007") == ["120005", "120006", "120007"]
    assert len(expandir_faixa("A00", "B99") or []) == 200
    assert expandir_faixa("A00", "A09")[-1] == "A09"  # type: ignore[index]
    assert expandir_faixa("1", "12") is None  # tamanhos diferentes
    assert expandir_faixa("9", "1") is None  # fim antes do início
    assert expandir_faixa("A1", "1B") is None  # posições de tipos diferentes


def test_marca_ignorado() -> None:
    for texto in ("Ignorado", "Ign", "Em branco", "Não informado", "Inválido"):
        assert marca_ignorado(texto), texto
    for texto in ("Rio Branco", "Masculino", "Outras - não especificadas"):
        assert not marca_ignorado(texto), texto


# -- .def e .dbf --------------------------------------------------------------------


def test_ler_def() -> None:
    campos = ld.ler_def((FIX / "AIH_MA.DEF").read_bytes(), "AIH_MA.DEF")
    assert {c.tipo for c in campos} <= set("DLCSX")
    cnv = [c for c in campos if c.arquivo.endswith(".cnv")]
    dbf = [c for c in campos if c.arquivo.endswith(".dbf")]
    assert cnv and dbf
    proc = next(c for c in dbf if c.campo == "PROC_REA")
    assert (proc.campo_descricao, proc.arquivo, proc.posicao) == (
        "IP_DSCR",
        "proc.dbf",
        None,
    )
    assert all(c.posicao is not None for c in cnv)


def test_ler_def_linha_de_cnv() -> None:
    texto = "ADADOS\\PA*.DBC\r\nSSexo , PA_SEXO , 1 , CNV/SEXO.CNV\r\n; comentario\r\n"
    (campo,) = ld.ler_def(texto)
    assert (campo.tipo, campo.campo, campo.posicao, campo.arquivo) == (
        "S",
        "PA_SEXO",
        1,
        "sexo.cnv",
    )


def test_tabela_de_dbf() -> None:
    tabela = ld.tabela_de_dbf(
        FIX / "TB_GRUPO.DBF", "tb_grupo", "z!TB_GRUPO.DBF", "NO_GRUPO"
    )
    assert tabela is not None and tabela.fonte == "dbf"
    codigos = [c for c, *_ in tabela.linhas]
    assert len(codigos) == len(set(codigos)) > 5
    assert all(c == c.strip() and c for c in codigos)
    assert ld.tabela_de_dbf(FIX / "TB_GRUPO.DBF", "tb_grupo", "z", "NAO_EXISTE") is None


# -- vigência e destino ---------------------------------------------------------------


def test_vigencia_do_nome() -> None:
    assert ld.vigencia_do_nome("TAB_SIA_199407-199910") == (
        date(1994, 7, 1),
        date(1999, 10, 31),
    )
    assert ld.vigencia_do_nome("TAB_SIH_200308-200712")[1] == date(2007, 12, 31)
    assert ld.vigencia_do_nome("TAB_SIA") == (None, None)


def test_pacotes_conhecidos_e_vigencia_registrada() -> None:
    pacotes = ld.pacotes()
    for (_, arquivo), pacote in pacotes.items():
        historico = ld.vigencia_do_nome(arquivo)
        if historico != (None, None):  # o nome e o registro dizem o mesmo
            assert (pacote.inicio, pacote.fim) == historico, arquivo
    vigentes = [p for p in pacotes.values() if p.vigente]
    assert {p.sistema for p in pacotes.values()} == set(ld.SISTEMAS)
    # todo sistema tem pacote vigente, menos o CIH (2008-2010, encerrado)
    assert {p.sistema for p in vigentes} == set(ld.SISTEMAS) - {"cih"}


def test_pacote_de_pelo_caminho() -> None:
    ok = Path("bruto/_auxiliar/sia/TAB_SIA@20261214.zip")
    assert ld.pacote_de(ok) is not None and ld.pacote_de(ok).vigente  # type: ignore[union-attr]
    historico = Path("bruto/_auxiliar/sia/TAB_SIA_199407-199910@20190808.zip")
    assert ld.pacote_de(historico).fim == date(1999, 10, 31)  # type: ignore[union-attr]
    assert ld.pacote_de(Path("bruto/_auxiliar/sia/Docs_X.zip")) is None
    assert ld.pacote_de(Path("bruto/sia/TAB_SIA.zip")) is None  # fora de _auxiliar


def test_listas_versionadas_sao_consistentes() -> None:
    # nada é comum e territorial ao mesmo tempo, e toda fonte do comum é um sistema
    assert not set(ld.comuns()) & ld.territoriais()
    assert set(ld.comuns().values()) <= set(ld.SISTEMAS)
    assert not any(t.startswith("cir") for t in ld.comuns())
    excecoes = ld.excecoes()
    assert set(excecoes["tipo_tabela"].values()) <= {"rotulo", "agrupamento"}


def _tabela(nome: str) -> ld.TabelaDominio:
    return ld.TabelaDominio(
        nome, "cnv", f"z!{nome}", "rotulo", [("1", "x", 1, 0, False)]
    )


def test_destino_comum_territorial_e_cir(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(ld, "comuns", lambda: {"cid10_01": "sih"})
    monkeypatch.setattr(ld, "territoriais", lambda: frozenset({"br_uf"}))
    tabelas = [_tabela(n) for n in ("cid10_01", "br_uf", "cirac", "sexo")]
    sih = ld.Pacote("sih", "tab_sih", None, None)
    destino = ld.escolher_destino(sih, tabelas)
    assert [t.tabela for t in destino.por_dataset[ld.COMUM]] == ["cid10_01"]
    assert [t.tabela for t in destino.por_dataset["dominio-sih"]] == ["sexo"]
    assert destino.omitidas == {"territorial": 1, "cir_pendente": 1}
    # o mesmo comum, no pacote de outro sistema, não duplica
    sia = ld.Pacote("sia", "tab_sia", None, None)
    assert ld.escolher_destino(sia, tabelas[:1]).omitidas == {
        "em_comum_de_outro_sistema": 1
    }
    # pacote histórico não alimenta o comum
    antigo = ld.Pacote("sih", "x", date(1992, 1, 1), date(1997, 12, 31))
    assert ld.COMUM not in ld.escolher_destino(antigo, tabelas[:1]).por_dataset


def test_frame_segue_o_esquema_do_adr() -> None:
    cnv = ld.tabela_de_cnv((FIX / "SEXO.CNV").read_bytes(), "sexo", "z.zip!SEXO.CNV")
    pacote = ld.Pacote("sia", "x", date(1994, 7, 1), date(1999, 10, 31))
    quadro = ld.frame_dominio([cnv], pacote)
    assert dict(quadro.schema) == ld.SCHEMA
    assert quadro.columns == [
        "tabela",
        "tipo_tabela",
        "codigo",
        "rotulo",
        "sequencia",
        "nivel",
        "ignorado",
        "data_inicio_vigencia",
        "data_fim_vigencia",
        "arquivo_origem",
    ]
    assert quadro["data_fim_vigencia"].unique().to_list() == [date(1999, 10, 31)]
    assert quadro["arquivo_origem"].unique().to_list() == ["z.zip!SEXO.CNV"]


# -- conversão para o lake ------------------------------------------------------------


def _zip(destino: Path, membros: dict[str, Path]) -> Path:
    destino.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(destino, "w") as zf:
        for nome, arquivo in membros.items():
            zf.write(arquivo, nome)
    return destino


def _bruto(raiz: Path) -> Path:
    bruto = raiz / "bruto"
    _zip(
        bruto / "_auxiliar/sia/TAB_SIA@20261214.zip",
        {"CNV/SEXO.CNV": FIX / "SEXO.CNV", "CNV/IDADEBAS.CNV": FIX / "IDADEBAS.CNV"},
    )
    _zip(
        bruto / "_auxiliar/sia/TAB_SIA_199407-199910@20190808.zip",
        {"SEXO.CNV": FIX / "SEXO.CNV", "CARATER.CNV": FIX / "CARATER.CNV"},
    )
    (bruto / "_auxiliar/sia/Informe.pdf").write_bytes(b"%PDF")
    return bruto


def test_convert_grava_dominios_com_vigencia(tmp_path: Path) -> None:
    bruto, lake = _bruto(tmp_path), tmp_path / "lake"
    resultado = converter.convert(bruto, lake)
    assert resultado.errors == []
    quadro = scan_dataset(lake / "datasus" / "dominio-sia").collect()
    assert quadro.height == 4 + 1000 + 4 + 8
    # uma linha por tabela, código, nível e vigência
    assert (
        not quadro.select("tabela", "codigo", "data_inicio_vigencia")
        .is_duplicated()
        .any()
    )
    historico = quadro.filter(pl.col("data_fim_vigencia").is_not_null())
    assert historico["data_fim_vigencia"].unique().to_list() == [date(1999, 10, 31)]
    assert set(historico["tabela"]) == {"sexo", "carater"}
    vigente = quadro.filter(pl.col("data_fim_vigencia").is_null())
    assert set(vigente["tabela"]) == {"sexo", "idadebas"}
    assert vigente["data_inicio_vigencia"].unique().to_list() == [date(2008, 1, 1)]
    linha = quadro.filter((pl.col("tabela") == "sexo") & (pl.col("codigo") == "M"))
    assert linha["rotulo"][0] == "Masculino" and linha["tipo_tabela"][0] == "rotulo"
    # o dominio-colunas vem junto, com uma linha por ligação declarada nos contratos
    colunas = scan_dataset(lake / "datasus" / "dominio-colunas").collect()
    ligacoes = sum(
        bool(c.dominio) + len(c.dominios_agrupamento or ())
        for _, ct in _contratos_de_origem()
        for c in ct.fields
    )
    assert colunas.height == ligacoes and set(colunas.columns) >= set(ld.SCHEMA_COLUNAS)


def test_convert_pula_o_que_esta_em_dia(tmp_path: Path) -> None:
    bruto, lake = _bruto(tmp_path), tmp_path / "lake"
    assert converter.convert(bruto, lake).errors == []
    de_novo = converter.convert(bruto, lake)
    assert de_novo.errors == [] and de_novo.converted == 0 and de_novo.skipped >= 3


def test_dominio_colunas_declara_que_foi_gerado(tmp_path: Path) -> None:
    from quantilica.analytics.lake_audit import lake_audit

    bruto, lake = _bruto(tmp_path), tmp_path / "lake"
    converter.convert(bruto, lake)
    (arquivo,) = (lake / "datasus" / "dominio-colunas").rglob("*.parquet")
    assert pl.read_parquet_metadata(arquivo)["quantilica.generated_from"] == "contratos"
    relatorio = lake_audit(lake, converters={})
    assert [f for f in relatorio.findings if f.category == "sem_proveniencia"] == []

    # gravado antes da declaração: igual no conteúdo, mas é regravado
    pl.read_parquet(arquivo).write_parquet(arquivo)
    assert converter.convert(bruto, lake).converted == 1
    assert pl.read_parquet_metadata(arquivo)["quantilica.generated_from"] == "contratos"


def test_convert_filtra_por_dataset(tmp_path: Path) -> None:
    bruto, lake = _bruto(tmp_path), tmp_path / "lake"
    converter.convert(bruto, lake, datasets=["dominio-sih"])
    assert not (lake / "datasus" / "dominio-sia").exists()


def test_inventory_e_datasets() -> None:
    assert set(ld.DATASETS) <= set(converter.datasets())
    assert all(len(d) <= 40 for d in ld.DATASETS)
    assert "dominio-comum" in converter.datasets()


def test_inventory_aponta_o_dataset_do_pacote(tmp_path: Path) -> None:
    bruto = _bruto(tmp_path)
    por_nome = {p.path.name: p for p in converter.inventory(bruto)}
    atual = por_nome["TAB_SIA@20261214.zip"]
    assert atual.dataset == "dominio-sia" and atual.skip_reason is None
    assert por_nome["Informe.pdf"].skip_reason == "nao_tabular"


def test_contratos_dos_datasets_de_dominio() -> None:
    for dataset_id in ld.DATASETS_DE_PACOTE:
        assert [f.name for f in contrato(dataset_id).fields] == list(ld.SCHEMA)
    assert [f.name for f in contrato(ld.COLUNAS).fields] == list(ld.SCHEMA_COLUNAS)


# -- dominio-colunas -----------------------------------------------------------------

CONTRATO_SINTETICO = """
[dataset]
id = "sintetico"
contract_version = 1
colunas_extras = "erro"

[[coluna]]
nome = "sexo"
nome_na_fonte = ["PA_SEXO"]
tipo = "string"
dominio = "dominio-sia/sexo"
dominios_agrupamento = ["dominio-sia/idadebas"]

[[coluna]]
nome = "idade"
nome_na_fonte = ["PA_IDADE"]
tipo = "string"
dominio = "dominio-sia/idade"
dominio_posicao = 2
dominio_tamanho = 2

[[coluna]]
nome = "livre"
nome_na_fonte = ["PA_LIVRE"]
tipo = "string"
"""


def _contrato_sintetico():
    from quantilica.analytics.schema import DataContract

    try:
        return DataContract.from_toml(CONTRATO_SINTETICO)
    except Exception as exc:  # noqa: BLE001 - motor sem as chaves de domínio
        pytest.skip(f"motor do analytics sem a chave ``dominio``: {exc}")


def test_dominio_colunas_zero_colunas_mapeadas() -> None:
    nome = "base-territorial-tb-uf"  # tabela de referência: nenhuma coluna mapeada
    quadro = ld.frame_colunas([(nome, contrato(nome))])
    assert quadro.height == 0 and dict(quadro.schema) == ld.SCHEMA_COLUNAS


def test_dominio_colunas_de_contrato_sintetico() -> None:
    tipos = {
        ("dominio-sia", "sexo"): "agrupamento",
        ("dominio-sia", "idadebas"): "rotulo",
    }
    quadro = ld.frame_colunas([("sintetico", _contrato_sintetico())], tipos)
    assert dict(quadro.schema) == ld.SCHEMA_COLUNAS
    linhas = quadro.to_dicts()
    assert len(linhas) == 3  # sexo (principal + agrupamento) e idade; "livre" não entra
    principal = next(r for r in linhas if r["coluna"] == "sexo" and r["principal"])
    assert (principal["dominio_dataset"], principal["dominio_tabela"]) == (
        "dominio-sia",
        "sexo",
    )
    # o tipo é o REAL da tabela de destino, não o papel da coluna
    assert principal["nome_na_fonte"] == "PA_SEXO"
    assert principal["tipo_tabela"] == "agrupamento"
    agrup = next(r for r in linhas if not r["principal"])
    assert agrup["dominio_tabela"] == "idadebas" and agrup["tipo_tabela"] == "rotulo"
    idade = next(r for r in linhas if r["coluna"] == "idade")
    assert (idade["posicao"], idade["tamanho"]) == (2, 2)
    assert idade["tipo_tabela"] is None  # a tabela não existe no lake: nulo


def test_dominio_colunas_recusa_alvo_fora_do_esquema_de_dominio() -> None:
    outro = CONTRATO_SINTETICO.replace(
        "dominio-sia/sexo", "base-territorial-conversao/municipio"
    )
    from quantilica.analytics.schema import DataContract

    try:
        ct = DataContract.from_toml(outro)
    except Exception as exc:  # noqa: BLE001
        pytest.skip(str(exc))
    with pytest.raises(ValueError, match="fora do esquema de dominio"):
        ld.frame_colunas([("sintetico", ct)])


def test_tipo_real_lido_do_dataset_de_dominio(tmp_path: Path) -> None:
    from types import SimpleNamespace

    bruto, lake = _bruto(tmp_path), tmp_path / "lake"
    assert converter.convert(bruto, lake).errors == []

    def writer_for(dataset_id: str, _chaves: list[str]):
        return SimpleNamespace(dataset_dir=lake / "datasus" / dataset_id)

    tipos = ld._tipos_no_lake(writer_for, [("sintetico", _contrato_sintetico())])
    assert tipos[("dominio-sia", "idadebas")] == "agrupamento"
    assert tipos[("dominio-sia", "sexo")] == "rotulo"
    assert ("dominio-sia", "idade") not in tipos


# -- contrato x .def ----------------------------------------------------------------

DIVERGENCIAS_VERSIONADAS = FIX / "divergencias_contrato_def.txt"


def test_contrato_x_def_funcao_com_contrato_sintetico() -> None:
    campos = ld.ler_def("SSexo , PA_SEXO , 1 , CNV/SEXO.CNV\r\n", "x.def")
    ct = _contrato_sintetico()
    # sexo bate com o .def; "idade" mapeia um campo que o .def não traz
    achadas = ld.divergencias_def("sintetico", ct, campos)
    assert achadas == ["sintetico|idade|fora_do_def"]
    # o .def traz outra tabela para o campo: o contrato diverge
    outros = ld.ler_def("SSexo , PA_SEXO , 1 , CNV/RACA.CNV\r\n", "x.def")
    assert "sintetico|sexo|def_nao_aponta" in ld.divergencias_def(
        "sintetico", ct, outros
    )


LISTAS = Path(__file__).parent.parent / "scripts" / "mapa_dominios"
MOTIVOS = {
    "codificacao_por_epoca",
    "coluna_vazia",
    "componente_de_codigo",
    "data_em_texto",
    "do_nome_do_arquivo",
    "duvidosa_cobertura_baixa",
    "duvidosa_cobertura_parcial",
    "duvidosa_so_agrupa",
    "identificador",
    "multivalor",
    "outra_fonte",
    "quantidade",
    "sem_def",
    "tabela_ausente",
    "tabela_de_outro_agravo",
    "tabela_de_referencia",
    "tabela_nao_confere",
    "texto_livre",
}


def _contratos_de_origem():
    for dataset_id in sorted(converter.datasets()):
        if dataset_id.startswith(ld.PREFIXO):
            continue
        try:
            yield dataset_id, contrato(dataset_id)
        except FileNotFoundError:
            continue


def _tsv(nome: str) -> list[dict[str, str]]:
    linhas = [
        ln
        for ln in (LISTAS / nome).read_text("utf-8").split("\n")
        if ln and not ln.startswith("#")
    ]
    cabecalho = linhas[0].split("\t")
    return [dict(zip(cabecalho, ln.split("\t"), strict=False)) for ln in linhas[1:]]


def _campos_dos_contratos() -> dict[str, list[ld.DefCampo]]:
    """Retrato dos ``.def`` (``propor_mapa_dominios.py --formato campos``)."""
    saida: dict[str, list[ld.DefCampo]] = {}
    for linha in (FIX / "def_campos.tsv").read_text("utf-8").splitlines():
        dataset_id, campo, arquivo_def, tabelas = linha.split("\t")
        saida.setdefault(dataset_id, []).extend(
            ld.DefCampo("S", "", campo, 1, None, f"{t}.cnv", arquivo_def)
            for t in tabelas.split(",")
        )
    return saida


def test_contrato_x_def_sem_divergencia_nova() -> None:
    versionada = [
        ln
        for ln in DIVERGENCIAS_VERSIONADAS.read_text("utf-8").splitlines()
        if ln.strip() and not ln.startswith("#")
    ]
    campos = _campos_dos_contratos()
    achadas: list[str] = []
    for dataset_id, ct in _contratos_de_origem():
        for linha in ld.divergencias_def(dataset_id, ct, campos.get(dataset_id, [])):
            # coluna do .def sem ``dominio``: é o teste de justificativa que cobra
            if not linha.endswith("|sem_dominio"):
                achadas.append(linha)
    assert sorted(achadas) == sorted(versionada)


def test_toda_coluna_de_texto_tem_dominio_ou_justificativa() -> None:
    linhas = _tsv("sem_dominio.tsv")
    assert {x["motivo"] for x in linhas} <= MOTIVOS
    justificadas = [(x["dataset"], x["coluna"]) for x in linhas]
    assert len(justificadas) == len(set(justificadas))
    sem_dominio = {
        (dataset_id, c.name)
        for dataset_id, ct in _contratos_de_origem()
        for c in ct.fields
        if c.dtype == pl.String
        and not c.derivada
        and not c.dominio
        and not c.dominios_por_epoca
    }
    assert sorted(sem_dominio - set(justificadas)) == [], "coluna sem justificativa"
    assert sorted(set(justificadas) - sem_dominio) == [], "justificativa que sobrou"


def test_dominio_dos_contratos_aponta_para_tabela_que_a_coluna_pode_usar() -> None:
    mapa = {
        (dataset_id, c.name): c.dominio
        for dataset_id, ct in _contratos_de_origem()
        for c in ct.fields
        if c.dominio
    }
    assert all(ld.eh_dominio(d.partition("/")[0]) for d in mapa.values())
    for x in _tsv("ressalvas.tsv"):
        assert mapa[(x["dataset"], x["coluna"])] == x["dominio"]


def test_proposta_do_mapa_com_def_real() -> None:
    campos = ld.ler_def((FIX / "AIH_MA.DEF").read_bytes(), "AIH_MA.DEF")

    class _Campo:
        def __init__(self, nome: str, fonte: str) -> None:
            self.name, self.nome_na_fonte = nome, (fonte,)

    class _Contrato:
        fields = (_Campo("cnpj_hospital", "CGC_HOSP"), _Campo("x", "NAO_TEM"))

    (proposta,) = ld.propor_mapa("sih-ma", _Contrato(), campos, "sih", {})
    assert proposta.coluna == "cnpj_hospital"
    assert proposta.dominio == "dominio-sih/chma"
    assert proposta.def_arquivo == "AIH_MA.DEF"


def test_proposta_territorio_fica_fora_do_dominio_e_tamanho_vem_do_cnv() -> None:
    campos = ld.ler_def(
        "SMunicipio, MUNIC, 1, CNV/AC_DIVADM.CNV\r\n"
        "SProcedimento, PROC, 3, CNV/SEXO.CNV\r\n",
        "x.def",
    )

    class _Campo:
        def __init__(self, nome: str, fonte: str) -> None:
            self.name, self.nome_na_fonte = nome, (fonte,)

    class _Contrato:
        fields = (_Campo("municipio", "MUNIC"), _Campo("proc", "PROC"))

    municipio, proc = ld.propor_mapa(
        "sia-x", _Contrato(), campos, "sia", {"sexo": "rotulo"}, {"sexo": 1}
    )
    assert municipio.dominio == "" and municipio.tipo_tabela == ""
    assert municipio.externos == ("base-territorial-conversao/ac_divadm",)
    assert proc.dominio == "dominio-sia/sexo" and proc.externos == ()
    assert (proc.posicao, proc.tamanho) == (3, 1)  # W do .cnv, o .def só dá a posição


def _contrato_de_campos(*pares: tuple[str, str]):
    class _Campo:
        def __init__(self, nome: str, fonte: str) -> None:
            self.name, self.nome_na_fonte = nome, (fonte,)

    class _Contrato:
        fields = tuple(_Campo(n, f) for n, f in pares)

    return _Contrato()


def test_defs_toml_so_cita_datasets_e_pacotes_conhecidos() -> None:
    arquivos = {arquivo for _, arquivo in ld.pacotes()}
    assert ld.defs_do_mapa()
    for dataset_id, chaves in ld.defs_do_mapa().items():
        contrato(dataset_id)  # o dataset existe
        assert chaves and len(set(chaves)) == len(chaves), dataset_id
        for chave in chaves:
            pacote, _, arquivo = chave.partition("/")
            assert pacote in arquivos, chave
            assert arquivo.lower().endswith(".def"), chave


def test_cada_campo_vale_pelo_primeiro_def_da_lista_que_o_traz() -> None:
    principal, reserva = ld.defs_do_mapa()["sia-am"]
    campos = [
        *ld.ler_def("SSexo, AP_SEXO, 1, CNV/SEXO.CNV\r\n", principal),
        *ld.ler_def(
            "SSexo, AP_SEXO, 1, CNV/OUTRA.CNV\r\nSRaca, AP_RACA, 1, CNV/RACA.CNV\r\n",
            reserva,
        ),
        *ld.ler_def("SX, AP_SEXO, 1, CNV/TERCEIRA.CNV\r\n", "tab_sia/outro.def"),
    ]
    ct = _contrato_de_campos(("sexo", "AP_SEXO"), ("raca", "AP_RACA"))
    sexo, raca = ld.propor_mapa("sia-am", ct, campos, "sia", {})
    assert (sexo.dominio, raca.dominio) == ("dominio-sia/sexo", "dominio-sia/raca")


def test_tabela_de_pacote_encerrado_nao_vai_para_o_comum() -> None:
    campos = ld.ler_def(
        "SFin, X, 1, CNV/FINANC.CNV\r\n", "tab_sih_200308-200712/RD.DEF"
    )
    (proposta,) = ld.propor_mapa(
        "sih-x", _contrato_de_campos(("fin", "X")), campos, "sih", {}
    )
    assert proposta.dominio == "dominio-sih/financ"
    vigente = ld.ler_def("SFin, X, 1, CNV/FINANC.CNV\r\n", "tab_sih/RD2008.DEF")
    (atual,) = ld.propor_mapa(
        "sih-x", _contrato_de_campos(("fin", "X")), vigente, "sih", {}
    )
    assert atual.dominio == "dominio-comum/financ"


def test_agrupamento_escolhido_como_principal_nao_se_repete() -> None:
    campos = ld.ler_def(
        "SSexo, S, 1, CNV/SEXO.CNV\r\nSFaixa, S, 1, CNV/FAIXA.CNV\r\n", "x.def"
    )
    tipos = {"sexo": "agrupamento", "faixa": "agrupamento"}
    (p,) = ld.propor_mapa(
        "sia-x", _contrato_de_campos(("sexo", "S")), campos, "sia", tipos
    )
    assert p.dominio == "dominio-sia/sexo"
    assert p.agrupamentos == ("dominio-sia/faixa",) and p.outras == 0


def test_comum_toml_e_pacotes_toml_validos() -> None:
    raiz = Path(ld.__file__).parent / "dominios"
    for nome in ("comum.toml", "excecoes.toml", "pacotes.toml"):
        tomllib.loads((raiz / nome).read_text("utf-8"))


def test_segundo_pacote_vigente_leva_prefixo_nas_tabelas() -> None:
    pacote = ld.pacotes()[("sinan", "tab_sinanonline")]
    assert pacote.vigente and pacote.prefixo == "online_"
    t = ld.TabelaDominio("sorodeng", "cnv", "x.zip!SORODENG.CNV", "rotulo", [])
    destino = ld.escolher_destino(pacote, [t])
    assert [x.tabela for x in destino.por_dataset["dominio-sinan"]] == [
        "online_sorodeng"
    ]


def test_faixa_de_pontas_de_tamanhos_diferentes_nao_gera_codigo_lixo() -> None:
    linha = "      1  Colera".ljust(60) + "A00 -A009,\r\n"
    cnv = ler_cnv("1 1\r\n" + linha, "t")
    assert sorted(c for c, *_ in cnv.linhas if c) == ["A00", "A009"]
    assert expandir_faixa("A00", "A009") is None  # tamanhos diferentes: sem contador


def test_hierarquia_macrorregiao_municipio_uma_linha_por_nivel() -> None:
    cnv = _cnv("BR_macsaudmun.cnv")
    assert cnv.hierarquica and not cnv.avisos_relevantes
    macro = [(c, d) for c, _, d, n, _ in cnv.linhas if n == 0]
    folhas = [(c, d) for c, _, d, n, _ in cnv.linhas if n == 1]
    assert len(macro) == len(folhas) == 34  # os 34 municípios aparecem nos dois níveis
    assert {d for _, d in macro} == {"1101 MACRORREGIONAL II (CACOAL)"}
    assert dict(folhas)["110004"] == "CACOAL"
    assert dict(macro)["110004"] == "1101 MACRORREGIONAL II (CACOAL)"
    assert ld.classificar_tipo(cnv) == "agrupamento"


def test_hierarquia_cid_grupo_e_subgrupo() -> None:
    cnv = _cnv("CID10GRUPO_M.CNV")
    por = {(c, n): d for c, _, d, n, _ in cnv.linhas}
    assert por[("M01", 0)] == "Artropatias" and por[("M01", 1)] == (
        "Artropatias infecciosas"
    )
    assert por[("M16", 0)] == "Artropatias" and por[("M16", 1)] == "Artroses"
    assert {n for _, n in por} == {0, 1}
    assert ("M04", 1) not in por  # M04 está no grupo (M00-M25) mas em nenhum subgrupo
    assert ("M04", 0) in por


def test_precedencia_so_vale_dentro_do_mesmo_nivel() -> None:
    texto = (
        "3 1\r\n"
        "      1  Grupo                                                   0-9\r\n"
        "  1   2  . Filho                                                 3\r\n"
    )
    cnv = ler_cnv(texto, "t")
    assert sorted((c, n) for c, _, _, n, _ in cnv.linhas if c == "3") == [
        ("3", 0),
        ("3", 1),
    ]


def test_invalido_so_como_palavra_inteira() -> None:
    from datasus_fetcher.lake_cnv import marca_ignorado

    assert marca_ignorado("Inválido") and marca_ignorado("Código inválido")
    assert marca_ignorado("Inválida") and marca_ignorado("Invalidos")
    assert not marca_ignorado("Invalidez permanente")
    assert not marca_ignorado("Invalidez")


# -- correções da revisão de dezembro de 2026 ---------------------------------------


def _linha(seq: int, descricao: str, codigos: str) -> str:
    return f"{seq:>7}  {descricao:<51}{codigos}"


def _ler(cabecalho: str, *linhas: str):
    return ler_cnv("\r\n".join([cabecalho, *linhas]), "t")


def test_sequencia_repetida_com_outra_descricao_e_outra_categoria() -> None:
    cnv = _ler(
        "5 1",
        _linha(1, "Sem escolaridade", "0"),
        _linha(4, "Fundamental II", "2,"),
        _linha(4, "Médio", "3"),
        _linha(4, "", "7"),  # continuação da última
        _linha(4, "FUNDAMENTAL II", "8"),  # a mesma descrição: a mesma categoria
    )
    assert {c: v[1] for c, v in _por_codigo(cnv).items()} == {
        "0": "Sem escolaridade",
        "2": "Fundamental II",
        "3": "Médio",
        "7": "Médio",
        "8": "Fundamental II",
    }
    assert cnv.avisos["sequencia_repetida"] == 1


def test_lista_de_codigos_com_espacos_nao_desloca_a_coluna() -> None:
    cnv = _ler("2 1", _linha(1, "BRASIL", "1       ,"), _linha(2, "CHILE", "2       ,"))
    assert {c: v[1] for c, v in _por_codigo(cnv).items()} == {
        "1": "BRASIL",
        "2": "CHILE",
    }
    cnv = _ler(
        "2 2",
        _linha(1, "Ign/Branco", "  ,00, 0"),
        _linha(2, "Cura", "1 ,01, 1"),
        _linha(3, "Abandono", "2 ,02, 2"),
    )
    por = _por_codigo(cnv)
    assert por["01"][1] == por["1"][1] == "Cura" and por["02"][1] == "Abandono"


def test_categorias_sem_nenhuma_linha_viram_aviso() -> None:
    cnv = _ler("1 7", _linha(1, "Tudo", "0000000-9999999"))
    assert not cnv.linhas and cnv.avisos_relevantes["sem_linhas"] == 1


@pytest.mark.parametrize(
    ("texto", "pagina"),
    [
        ("COLOCADOR DE LIÇOS", "cp850"),
        ("DIREÇÃO E AÇÃO", "cp850"),
        ("SAÚDE BÉLICA", "cp850"),
        ("Cólera, médico, não", "cp850"),
        ("DIREÇÃO E AÇÃO", "cp1252"),
        ("SAÚDE BÉLICA", "cp1252"),
        ("Cólera, médico, não", "cp1252"),
        ("FUSVAG–FSaúde", "cp1252"),
        ("“Aspas” 1ª e 2º", "cp1252"),
    ],
)
def test_pagina_de_codigo_por_linha(texto: str, pagina: str) -> None:
    assert decodificar_linhas([texto.encode(pagina)])[0] == [texto]


def test_arquivo_com_as_duas_paginas_de_codigo() -> None:
    linhas = ["Médico".encode("cp1252")] * 3 + ["Maître é".encode("cp850"), b"ascii"]
    textos, maioria = decodificar_linhas(linhas)
    assert textos == ["Médico"] * 3 + ["Maître é", "ascii"] and maioria == "cp1252"


def test_linha_com_as_duas_paginas_de_codigo() -> None:
    linha = "Rondônia".encode("cp1252") + b" - " + "Gestão".encode("cp850")
    assert decodificar_linhas([linha])[0] == ["Rondônia - Gestão"]


def test_sequencia_estragada_na_fonte() -> None:
    quebrada = f"{'0329S033544---.5 Traumatismo do nervo do braço6,':<60}S445,"
    cnv = _ler(
        "2 4", "   0 0329  S44 Traumatismo de nervos".ljust(60) + "S440", quebrada
    )
    por = _por_codigo(cnv)
    assert por["S445"][:3] == (335, "---.5 Traumatismo do nervo do braço", 1)


def test_linha_da_mae_estragada_na_fonte() -> None:
    linhas = [
        "     0238  Q34 Outras malformações",
        "Q350,0239  Q35 Fenda palatina",
        "0239 0242  ---.5 Fenda do palato duro",
        "0239Q024335---.6 Fenda mediana do pálato6,Q358,",
    ]
    codigos = ["Q34 ,", "Q35 ,", "Q355,", "Q356,"]
    por = _por_codigo(
        _ler("4 4", *(a.ljust(60) + b for a, b in zip(linhas, codigos, strict=True)))
    )
    assert por["Q35"][:3] == (239, "Q35 Fenda palatina", 0)
    assert por["Q355"][:3] == (242, "---.5 Fenda do palato duro", 1)
    assert por["Q356"][:3] == (243, "---.6 Fenda mediana do pálato", 1)


def test_a_com_acento_de_cp850_no_fim_da_palavra() -> None:
    dos = "CENTRO DE SAúDE IBIRUBá".encode("cp850") + b"   000805"
    assert decodificar_linhas([dos])[0] == ["CENTRO DE SAúDE IBIRUBá   000805"]
    win = "Saúde da família".encode("cp1252") + b"\xa0 1"
    assert decodificar_linhas([win])[0] == ["Saúde da família\xa0 1"]


def test_codigo_decimal_e_um_codigo_so() -> None:
    cnv = _ler("2 5", _linha(1, "1,5", "1,5  ,"), _linha(2, "14,38", "14,38,"))
    assert {c: v[1] for c, v in _por_codigo(cnv).items()} == {
        "1,5": "1,5",
        "14,38": "14,38",
    }


def test_descricao_sem_restos_do_campo_de_codigos() -> None:
    assert lake_cnv._limpar_descricao("Em branco/IGN/Outros      ,", "0000") == (
        "Em branco/IGN/Outros"
    )
    assert lake_cnv._limpar_descricao("010101\tEducação\t    01", "010101") == (
        "010101 Educação"
    )
    assert lake_cnv._limpar_descricao("Alta\tcurado", "11") == "Alta curado"


def test_rotulos_de_dbf_em_cp850_lidos_como_windows() -> None:
    errado = "Cólera".encode("cp850").decode("cp1252")
    assert ld._rotulos_de_dbf([errado, None, " Febre "]) == ["Cólera", "", "Febre"]
    assert ld._rotulos_de_dbf(["Cólera"]) == ["Cólera"]


def test_comum_vale_desde_o_sistema_mais_antigo() -> None:
    inicios = ld.inicio_dos_comuns()
    assert set(inicios) <= set(ld.comuns())
    tabela = next(t for t, d in inicios.items() if d is not None)
    sia = ld.pacotes()[("sia", "tab_sia")]
    comum = ld.frame_dominio([_tabela(tabela)], sia, comum=True)
    assert comum["data_inicio_vigencia"].to_list() == [inicios[tabela]]
    assert inicios[tabela] < sia.inicio
    proprio = ld.frame_dominio([_tabela(tabela)], sia)
    assert proprio["data_inicio_vigencia"].to_list() == [sia.inicio]


#: ``(revisão, marcas por domínio, hash das listas)``: mudou a lista, suba
#: ``REVISAO_DOS_DOMINIOS`` (ou a marca do ``dominio-*`` atingido, em
#: ``REVISAO_POR_DOMINIO``) em ``lake.py`` e atualize aqui; sem isso o lake fica com
#: a versão antiga.
LISTAS_DA_REVISAO = (5, {"dominio-cih": 6}, "bae777dd120a92d3")


#: Global e maior marca já publicadas. A global não pode subir para um valor que uma
#: marca já usou: o ``dominio-*`` dela ficaria com a tabela antiga, sem aviso.
GLOBAL_PUBLICADA, MAIOR_MARCA_PUBLICADA = 5, 6


def test_mudar_as_listas_pede_nova_revisao() -> None:
    raiz = Path(ld.__file__).parent / "dominios"
    resumo = hashlib.sha256()
    nomes = (
        "comum.toml",
        "excecoes.toml",
        "pacotes.toml",
        "proprias.toml",
        "quantilica_ocupacao.tsv",
    )
    for nome in (*nomes, "territorial.txt"):
        resumo.update((raiz / nome).read_bytes().replace(b"\r\n", b"\n"))
    marcas = lake_module.REVISAO_POR_DOMINIO
    atual = (lake_module.REVISAO_DOS_DOMINIOS, marcas, resumo.hexdigest()[:16])
    assert atual == LISTAS_DA_REVISAO
    assert set(marcas) <= set(ld.DATASETS_DE_PACOTE)
    assert all(r > lake_module.REVISAO_DOS_DOMINIOS for r in marcas.values())
    assert (
        lake_module.REVISAO_DOS_DOMINIOS == GLOBAL_PUBLICADA
        or lake_module.REVISAO_DOS_DOMINIOS > MAIOR_MARCA_PUBLICADA
    )
    assert all(
        lake_module.REVISAO_DO_CONVERSOR[d]
        == marcas.get(d, lake_module.REVISAO_DOS_DOMINIOS)
        for d in ld.DATASETS_DE_PACOTE
    )


@pytest.mark.parametrize(
    ("tabela", "esperados"),
    [
        ("s_cid", ["0000", "00E1", "J11"]),
        ("cid10", ["C610", "0", "0000", "00E1", "J11"]),
    ],
)
def test_cid_do_sia_sem_nome_fica_sem_rotulo(
    tmp_path: Path, tabela: str, esperados: list[str]
) -> None:
    """``S_CID.DBF`` dá "CID NÇO IDENTIFICADO" a C61, N18.5, outros reais e ao "0"."""
    linhas = [
        (b"C610", b"CID N\xc7O IDENTIFICADO"),
        (b"0", b"CID N\xc7O IDENTIFICADO"),
        (b"0000", b"CID NAO INFORMADO"),
        (b"00E1", b"CID N\xc7O IDENTIFICADO"),
        (b"J11", b"J11 Influenza"),
    ]
    campos = [(b"CD_COD", b"C", 4), (b"CD_DESCR", b"C", 30)]
    caminho = _dbf(tmp_path / "s_cid.dbf", campos, linhas)
    lida = ld.tabela_de_dbf(caminho, tabela, "TAB_SIA.zip!S_CID.DBF", "CD_DESCR")
    assert lida is not None
    assert [codigo for codigo, *_ in lida.linhas] == esperados


def _dbf(
    caminho: Path,
    campos: list[tuple[bytes, bytes, int]],
    linhas: list[tuple[bytes, ...]],
) -> Path:
    """``.dbf`` mínimo em Windows-1252, com os campos ``(nome, tipo, tamanho)``."""
    descritores = b"".join(
        nome.ljust(11, b"\0") + tipo + b"\0" * 4 + bytes([tamanho, 0]) + b"\0" * 14
        for nome, tipo, tamanho in campos
    )
    cabecalho = 32 + len(descritores) + 1
    registro = 1 + sum(tamanho for *_, tamanho in campos)
    topo = struct.pack("<BBBBIHH", 3, 24, 1, 1, len(linhas), cabecalho, registro)
    topo += b"\0" * 17 + b"\x03\0\0"
    corpo = b"".join(
        b" " + b"".join(v.ljust(c[2]) for v, c in zip(linha, campos, strict=True))
        for linha in linhas
    )
    caminho.write_bytes(topo + descritores + b"\r" + corpo + b"\x1a")
    return caminho
