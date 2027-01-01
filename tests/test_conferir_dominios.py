"""``scripts/conferir_dominios.py``: ligações dos contratos já conferidas com o dado.

``ligacoes_conferidas.tsv`` e ``conflitos.tsv`` são a saída do script sobre o lake e os
pacotes inteiros, que não cabem no repositório; aqui se confere a saída guardada contra
os contratos e contra a lista do que foi aceito.
"""

import importlib.util
import sys
from fnmatch import fnmatchcase
from pathlib import Path

import polars as pl
import pytest

from datasus_fetcher.meta import datasets as META_DATASETS

_RAIZ = Path(__file__).parents[1]
_SPEC = importlib.util.spec_from_file_location(
    "conferir_dominios", _RAIZ / "scripts" / "conferir_dominios.py"
)
assert _SPEC and _SPEC.loader
conferir = importlib.util.module_from_spec(_SPEC)
sys.modules[_SPEC.name] = conferir  # dataclass procura o módulo pelo nome
_SPEC.loader.exec_module(conferir)

_FIX = Path(__file__).parent / "fixtures" / "dominios"
_ACEITOS = _RAIZ / "scripts" / "mapa_dominios" / "conflitos_aceitos.tsv"
_CHAVE = ("dataset", "coluna", "dominio", "candidata")


def _tsv(caminho: Path) -> list[dict[str, str]]:
    linhas = [
        ln
        for ln in caminho.read_text("utf-8").split("\n")
        if ln and not ln.startswith("#")
    ]
    cabecalho = linhas[0].split("\t")
    return [dict(zip(cabecalho, ln.split("\t"), strict=True)) for ln in linhas[1:]]


def _ligacoes_dos_contratos() -> set[tuple[str, ...]]:
    return {
        (
            lg.dataset,
            lg.coluna,
            lg.dominio,
            *map(_texto, (lg.posicao, lg.tamanho, lg.desde, lg.ate)),
        )
        for dataset_id in META_DATASETS
        for lg, _ in conferir.ligacoes(dataset_id)
    }


def _texto(valor: object) -> str:
    return "" if valor is None else str(valor)


def test_toda_ligacao_dos_contratos_foi_conferida() -> None:
    conferidas = {
        tuple(x[c] for c in "dataset coluna dominio posicao tamanho desde ate".split())
        for x in _tsv(_FIX / "ligacoes_conferidas.tsv")
    }
    faltam = sorted(_ligacoes_dos_contratos() - conferidas)
    assert not faltam, f"rodar scripts/conferir_dominios.py: {faltam[:10]}"


def test_conflito_de_ligacao_existente_tem_aceite_e_nenhum_aceite_sobra() -> None:
    ligadas = {x[:3] for x in _ligacoes_dos_contratos()}
    aceitos = _tsv(_ACEITOS)
    assert all(a["motivo"] for a in aceitos)
    usados: set[int] = set()
    sem_aceite = []
    for conflito in _tsv(_FIX / "conflitos.tsv"):
        if tuple(conflito[c] for c in _CHAVE[:3]) not in ligadas:
            continue
        for i, aceito in enumerate(aceitos):
            if all(fnmatchcase(conflito[c], aceito[c]) for c in _CHAVE):
                usados.add(i)
                break
        else:
            sem_aceite.append(tuple(conflito[c] for c in _CHAVE))
    assert not sem_aceite, f"rótulo que pode estar errado: {sem_aceite[:10]}"
    sobram = [
        tuple(a[c] for c in _CHAVE) for i, a in enumerate(aceitos) if i not in usados
    ]
    assert not sobram


def _ligacao(dominio: str = "dominio-x/t") -> "conferir.Ligacao":
    return conferir.Ligacao("d", "c", dominio, None, None)


@pytest.mark.parametrize(
    ("a", "b", "iguais"),
    [
        ("Via pública", "VIA PUBLICA", True),
        ("1 Masculino", "Masculino", True),
        ("Homicídio", "Acidente", False),
        ("Com sequela", "Sem sequela", False),
        ("1 a 3 anos", "1 a 7 anos", False),
    ],
)
def test_mesmo_rotulo_so_tolera_grafia(a: str, b: str, iguais: bool) -> None:
    assert conferir.mesmo_rotulo(a, b, "1") is iguais


def test_conflito_so_com_codigo_presente_nos_anos_da_candidata() -> None:
    usada = conferir.Tabela({"1": "Acidente", "3": "Homicídio"}, 1)
    antiga = conferir.Tabela({"1": "Homicídio", "3": "Acidente"}, 1)
    candidata = conferir.Candidata("antigo", "", "t", None, "", 1979, 1995)
    [achado] = conferir.conflitos_da_ligacao(
        _ligacao(), usada, [(candidata, antiga)], [("1", 1990, 7), ("3", 2000, 9)]
    )
    assert (achado["registros"], achado["anos"]) == (7, "1990-1990")
    assert not conferir.conflitos_da_ligacao(
        _ligacao(), usada, [(candidata, antiga)], [("1", 2000, 7)]
    )


def test_sinal_de_cobertura_que_despenca_em_parte_dos_anos() -> None:
    usada = conferir.Tabela({"1": "A", "2": "B"}, 1)
    valores = [("1", 2000, 500), ("9", 2001, 500)]
    [achado] = conferir.sinais_por_ano(_ligacao(), usada, valores)
    assert (achado["candidata"], achado["anos"]) == ("anos/cobertura", "2001-2001")


def test_sinal_de_codigo_que_passa_a_dominar_num_ano() -> None:
    usada = conferir.Tabela({"1": "Nenhuma", "2": "1 a 3 anos", "9": "Ignorado"}, 1)
    valores = [("1", ano, 100) for ano in range(2000, 2005)]
    valores += [("2", ano, 1900) for ano in range(2000, 2005)]
    valores[0] = ("1", 2000, 1900)
    valores[5] = ("2", 2000, 100)
    [achado] = conferir.sinais_por_ano(_ligacao(), usada, valores)
    assert (achado["candidata"], achado["anos"]) == ("anos/codigos", "2000-2000")


_GENERICOS = _RAIZ / "scripts" / "mapa_dominios" / "genericos_aceitos.tsv"
_CHAVE_GENERICA = ("dataset", "coluna", "dominio", "codigo")


def test_rotulo_generico_frequente_tem_aceite_e_nenhum_aceite_sobra() -> None:
    ligadas = {x[:3] for x in _ligacoes_dos_contratos()}
    aceitos = _tsv(_GENERICOS)
    assert all(a["motivo"] for a in aceitos)
    usados: set[int] = set()
    sem_aceite = []
    for achado in _tsv(_FIX / "rotulos_genericos.tsv"):
        if tuple(achado[c] for c in _CHAVE_GENERICA[:3]) not in ligadas:
            continue
        for i, aceito in enumerate(aceitos):
            if all(fnmatchcase(achado[c], aceito[c]) for c in _CHAVE_GENERICA):
                usados.add(i)
                break
        else:
            sem_aceite.append(
                (*(achado[c] for c in _CHAVE_GENERICA), achado["dicionario"])
            )
    assert not sem_aceite, (
        f"{len(sem_aceite)} códigos frequentes com rótulo genérico: {sem_aceite}"
    )
    sobram = [
        tuple(a[c] for c in _CHAVE_GENERICA)
        for i, a in enumerate(aceitos)
        if i not in usados
    ]
    assert not sobram, f"aceite que não casa com nada: {sobram}"


@pytest.mark.parametrize(
    ("valor", "rotulo", "posicao", "oficial", "acusado"),
    [
        # tabela que já nasce errada: 3 é outra coisa
        ("3", "Ign/Branco", None, {"3": "Ex-fumante"}, True),
        # o dicionário não traz o código
        ("3", "Ign/Branco", None, {}, True),
        # o dicionário confirma
        ("3", "Ign/Branco", None, {"3": "Ignorado"}, False),
        # genérico de outra natureza
        ("8", "Ign/Branco", None, {"8": "Não se aplica"}, True),
        # zero que é uma quantidade, e não falta de informação
        ("00", "Ignorado", None, {}, True),
        # o recorte come o código: 06 vira 0
        ("06", "Ign/Branco", 1, {"6": "Não"}, True),
        # noves são a convenção de ignorado
        ("9", "Ign/Branco", None, {}, False),
        ("3", "Sim", None, {}, False),
    ],
)
def test_genericos_da_ligacao(
    valor: str,
    rotulo: str,
    posicao: int | None,
    oficial: dict[str, str],
    acusado: bool,
) -> None:
    codigo = valor[:1] if posicao else valor
    ligacao = conferir.Ligacao("d", "c", "dominio-x/t", posicao, posicao)
    tabela = conferir.Tabela({codigo: rotulo, "1": "Sim"}, len(codigo))
    achados = conferir.genericos_da_ligacao(
        ligacao, tabela, [(valor, 2020, 10), ("1", 2020, 90)], oficial
    )
    assert bool(achados) is acusado


def test_genericos_raros_nao_sao_acusados() -> None:
    ligacao = conferir.Ligacao("d", "c", "dominio-x/t", None, None)
    tabela = conferir.Tabela({"3": "Ign/Branco", "1": "Sim"}, 1)
    valores = [("3", 2020, 4), ("1", 2020, 996)]
    assert conferir.genericos_da_ligacao(ligacao, tabela, valores, {}) == []


def test_genericos_somam_os_codigos_do_mesmo_rotulo() -> None:
    """Faixa que só trata de menor de um ano dá "Ign" a cada idade adulta."""
    ligacao = conferir.Ligacao("d", "c", "dominio-x/t", None, None)
    idades = [str(400 + i) for i in range(1, 100)]
    tabela = conferir.Tabela({**dict.fromkeys(idades, "Ign"), "100": "< 7d"}, 3)
    valores = [(i, 2020, 2) for i in idades] + [("100", 2020, 99_000)]
    assert [
        (a["codigo"], a["registros"])
        for a in conferir.genericos_da_ligacao(ligacao, tabela, valores, {})
    ] == []
    valores = [(i, 2020, 20) for i in idades] + [("100", 2020, 90_000)]
    assert [
        a["codigo"] for a in conferir.genericos_da_ligacao(ligacao, tabela, valores, {})
    ] == ["varios"]


def test_categorias_do_dicionario() -> None:
    spec = importlib.util.spec_from_file_location(
        "extrair_categorias_sinan", _RAIZ / "scripts" / "extrair_categorias_sinan.py"
    )
    assert spec and spec.loader
    extrair = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(extrair)
    achadas: dict[str, str] = {}
    extrair.categorias_de_texto("1 – Sim; 2-Não\n06. Ex-fumante\nhá um ano", achadas)
    assert achadas == {"1": "Sim", "2": "Não", "6": "Ex-fumante há um ano"}


_RECORTES = _RAIZ / "scripts" / "mapa_dominios" / "recortes_aceitos.tsv"
_CHAVE_DO_RECORTE = ("dataset", "coluna", "dominio", "recorte")


def _recortes_das_ligacoes() -> list[dict[str, str]]:
    ligadas = {x[:3] for x in _ligacoes_dos_contratos()}
    return [
        x
        for x in _tsv(_FIX / "recortes.tsv")
        if tuple(x[c] for c in _CHAVE_DO_RECORTE[:3]) in ligadas
    ]


def test_recorte_tem_aceite_e_nenhum_aceite_sobra() -> None:
    aceitos = _tsv(_RECORTES)
    assert all(a["motivo"] for a in aceitos)
    usados: set[int] = set()
    sem_aceite = []
    for achado in _recortes_das_ligacoes():
        for i, aceito in enumerate(aceitos):
            if all(fnmatchcase(achado[c], aceito[c]) for c in _CHAVE_DO_RECORTE):
                usados.add(i)
                break
        else:
            sem_aceite.append(tuple(achado[c] for c in _CHAVE_DO_RECORTE))
    assert not sem_aceite, f"recorte não conferido: {sem_aceite[:10]}"
    sobram = [
        tuple(a[c] for c in _CHAVE_DO_RECORTE)
        for i, a in enumerate(aceitos)
        if i not in usados
    ]
    assert not sobram, f"aceite que não casa com nada: {sobram}"


def test_recorte_nao_transforma_codigo_em_zero() -> None:
    """``06`` lido como ``0``: nenhum aceite vale para isso."""
    zerados = [
        (x["dataset"], x["coluna"], x["zerado"], x["exemplos"])
        for x in _recortes_das_ligacoes()
        if float(x["zerado"]) >= 0.005
    ]
    assert not zerados, f"o recorte come o código: {zerados}"


@pytest.mark.parametrize(
    ("posicao", "tamanho", "valor", "esperado"),
    [
        (1, 1, "02", ("1.0000", "1.0000", "02>0=Ign/Branco (100%)")),
        (2, 1, "02", ("1.0000", "0.0000", "02>2=Crônica (100%)")),
        (1, 1, "2", None),
        (None, None, "02", None),
    ],
)
def test_recorte_da_ligacao(
    posicao: int | None,
    tamanho: int | None,
    valor: str,
    esperado: tuple[str, str, str] | None,
) -> None:
    ligacao = conferir.Ligacao("d", "c", "dominio-x/t", posicao, tamanho)
    tabela = conferir.Tabela({"0": "Ign/Branco", "2": "Crônica"}, 1)
    achado = conferir.recorte_da_ligacao(ligacao, tabela, [(valor, 2020, 10)])
    if esperado is None:
        assert achado is None
    else:
        assert achado is not None
        assert (achado["cortado"], achado["zerado"], achado["exemplos"]) == esperado


def test_recorte_menor_que_o_codigo_da_tabela_e_acusado() -> None:
    ligacao = conferir.Ligacao("d", "c", "dominio-x/t", 1, 1)
    tabela = conferir.Tabela({"10": "Dez"}, 2)
    assert conferir.recorte_da_ligacao(ligacao, tabela, [("1", 2020, 10)]) is not None


def test_sem_pacotes_o_exame_para(tmp_path: Path) -> None:
    """Sem os pacotes de um sistema não há candidata, e o conflito sumia calado."""
    with pytest.raises(SystemExit):
        conferir.main([str(tmp_path)] * 3 + ["--saida", str(tmp_path / "saida")])


def _periodo(desde: str | None, ate: str | None) -> "conferir.Ligacao":
    return conferir.Ligacao("d", "c", "dominio-x/t", None, None, desde, ate)


def test_periodo_so_ve_os_seus_anos_e_as_bordas() -> None:
    ligacao = _periodo("2000", "2001")
    valores = [("1", 1999, 5), ("1", 2000, 9), ("7", 2000, 1), ("1", 2001, 4)]
    dentro = conferir.do_periodo(ligacao, valores)
    assert [v[1] for v in dentro] == [2000, 2000, 2001]
    tabela = conferir.Tabela({"1": "A"}, 1)
    assert conferir.bordas(ligacao, tabela, dentro) == "2000:0.900 2001:1.000"
    assert ligacao.referencia is not None and ligacao.referencia.year == 2001
    assert _periodo("2000", "1999-10").referencia.day == 31
    assert _periodo("2000", None).referencia is None


def test_buraco_conta_o_que_nenhum_periodo_cobre() -> None:
    periodos = [_periodo(None, "1999"), _periodo("2002", None)]
    valores = [("1", 1999, 5), ("1", 2000, 3), ("", 2001, 8), ("2", 2001, 1)]
    achado = conferir.buraco(periodos, valores)
    assert achado is not None
    assert (achado["anos"], achado["registros"]) == ("2000-2001", 4)
    assert conferir.buraco(periodos, [("1", 2002, 1)]) is None


def test_corte_por_mes_so_em_conjunto_mensal() -> None:
    """Conjunto anual não tem ``mes`` no lake: o ``rotular`` recusaria."""
    for dataset_id in META_DATASETS:
        for ligacao, _ in conferir.ligacoes(dataset_id):
            if any("-" in v for v in (ligacao.desde, ligacao.ate) if v):
                assert dataset_id.startswith(("sia-", "sih-")), ligacao


def _periodos_das_ligacoes() -> dict[tuple[str, str], list[tuple[str, str]]]:
    achados: dict[tuple[str, str], list[tuple[str, str]]] = {}
    for dataset_id in META_DATASETS:
        for lg, _ in conferir.ligacoes(dataset_id):
            achados.setdefault((lg.dataset, lg.coluna), []).append(
                (lg.desde or "0000", lg.ate or "9999")
            )
    return achados


def _alcanca(periodos: list[tuple[str, str]], mes: str) -> bool:
    """``mes`` é ``AAAA-MM`` ou, no conjunto anual, ``AAAA``."""
    return any(
        desde[: len(mes)] <= mes <= (ate if len(ate) >= len(mes) else ate + "-12")
        for desde, ate in periodos
    )


def test_nenhum_periodo_alcanca_mes_em_que_o_cruzamento_falha() -> None:
    """Outra variável do registro desmente o rótulo: não há aceite possível."""
    periodos = _periodos_das_ligacoes()
    erradas = [
        tuple(x[c] for c in ("dataset", "coluna", "codigo", "mes", "sem_confirmacao"))
        for x in _tsv(_FIX / "cruzamentos.tsv")
        if x["mes"] != "*"
        and _alcanca(periodos.get((x["dataset"], x["coluna"]), []), x["mes"])
    ]
    assert not erradas, f"rótulo desmentido pelo dado: {erradas[:10]}"


def test_todo_cruzamento_de_ligacao_foi_feito() -> None:
    periodos = _periodos_das_ligacoes()
    feitos = {
        (x["dataset"], x["coluna"], x["codigo"])
        for x in _tsv(_FIX / "cruzamentos.tsv")
        if x["mes"] == "*"
    }
    for cruzamento in conferir.CRUZAMENTOS:
        chave = (cruzamento.dataset, cruzamento.coluna)
        if chave not in periodos:
            continue
        codigos = cruzamento.codigos or ("",)
        for codigo in codigos:
            assert any(f[:2] == chave and codigo in ("", f[2]) for f in feitos), (
                f"rodar scripts/conferir_dominios.py: {chave} {codigo}"
            )


def test_alcance_do_periodo() -> None:
    periodos = [("1994", "2005-01"), ("2005-04", "2005-06")]
    assert _alcanca(periodos, "2005-01") and _alcanca(periodos, "2005-05")
    assert not _alcanca(periodos, "2005-02") and not _alcanca(periodos, "2006-01")
    assert _alcanca([("2004", "9999")], "2004")
    assert _alcanca([("1992", "2007")], "2007-12")


def test_cruzamento_acusa_o_mes_desmentido() -> None:
    """``A.P.A.C.`` sem número de APAC: o erro que a contagem anual escondia."""
    apac = conferir.CRUZAMENTOS[0]
    linhas = pl.LazyFrame(
        {
            "codigo_instrumento_registro": ["A"] * 600,
            "numero_apac_legado": ["123"] * 300 + [""] * 200 + ["0000"] * 100,
            "ano": ["2005"] * 600,
            "mes": ["01"] * 300 + ["02"] * 300,
        }
    )
    achados = conferir.cruzar(linhas, apac)
    assert [(x["mes"], x["sem_confirmacao"]) for x in achados] == [
        ("*", 300),
        ("2005-02", 300),
    ]


def test_aceite_de_sinal_por_ano_traz_numeros() -> None:
    """A frase genérica escondeu um rótulo errado: cada aceite diz o que mediu."""
    vagos = [
        (a["dataset"], a["coluna"])
        for a in _tsv(_ACEITOS)
        if a["candidata"] == "anos/codigos"
        and (
            not any(c.isdigit() for c in a["motivo"])
            or "coerentes" in a["motivo"]
            or "*" in a["dataset"] + a["coluna"]
        )
    ]
    assert not vagos, f"aceite sem evidência: {vagos[:10]}"


def test_saidaperm_oficial_so_vale_de_2011() -> None:
    """De 2008 a 2010 os códigos 24 e 25 ainda têm o sentido antigo."""
    desde = {
        (dataset, ligacao.desde)
        for dataset in ("sih-rd", "sih-rj")
        for ligacao, _ in conferir.ligacoes(dataset)
        if ligacao.coluna == "codigo_cobranca"
        and ligacao.dominio.endswith("/saidaperm")
    }
    assert desde == {("sih-rd", "2011"), ("sih-rj", "2011")}


def test_cih_cr_le_o_motivo_de_saida_pela_tabela_propria() -> None:
    """A do pacote chama de doação linhas que não têm CID de doador."""
    dominios = [
        ligacao.dominio
        for ligacao, _ in conferir.ligacoes("cih-cr")
        if ligacao.coluna == "codigo_cobranca"
    ]
    assert dominios == ["dominio-cih/quantilica_saidaperm"]


_SALTOS = _RAIZ / "scripts" / "mapa_dominios" / "saltos_aceitos.tsv"
_CHAVE_DO_SALTO = ("dataset", "coluna", "dominio", "codigo")


def _chave(salto: dict[str, str], onde: str) -> tuple[str, ...]:
    return (*(salto[c] for c in _CHAVE_DO_SALTO), onde)


def _aceite_dos_saltos(
    saltos: list[dict[str, str]], aceitos: list[dict[str, str]]
) -> tuple[set[tuple[str, ...]], set[tuple[str, ...]]]:
    """``(saltos sem aceite, aceites sem salto)``, item a item (código, UF e ano)."""
    blocos = [a for a in aceitos if a["codigo"] == "*"]
    listados = {
        _chave(a, onde)
        for a in aceitos
        if a not in blocos
        for onde in a["onde"].split()
    }
    vistos: set[tuple[str, ...]] = set()
    blocos_usados: set[int] = set()
    sem_aceite = set()
    for salto in saltos:
        if salto["coluna"] in conferir.CADASTRO:
            for i, bloco in enumerate(blocos):
                if all(fnmatchcase(salto[c], bloco[c]) for c in _CHAVE_DO_SALTO[:3]):
                    blocos_usados.add(i)
                    break
            else:
                sem_aceite.add(_chave(salto, "*"))
            continue
        for onde in salto["onde"].split():
            vistos.add(_chave(salto, onde))
    sobram = listados - vistos
    sobram |= {_chave(b, "*") for i, b in enumerate(blocos) if i not in blocos_usados}
    return sem_aceite | (vistos - listados), sobram


def test_todo_salto_tem_aceite_e_nenhum_aceite_sobra() -> None:
    ligadas = {x[:3] for x in _ligacoes_dos_contratos()}
    aceitos = _tsv(_SALTOS)
    assert all(a["motivo"] for a in aceitos)
    for a in aceitos:
        if a["coluna"] in conferir.CADASTRO:
            continue
        assert not any(c in a[k] for k in _CHAVE_DO_SALTO for c in "*?["), a
        assert a["onde"] != "*", a
    saltos = [
        s
        for s in _tsv(_FIX / "saltos.tsv")
        if tuple(s[c] for c in _CHAVE_DO_SALTO[:3]) in ligadas
    ]
    sem_aceite, sobram = _aceite_dos_saltos(saltos, aceitos)
    assert not sem_aceite, (
        f"código que pode ter mudado de sentido: {sorted(sem_aceite)}"
    )
    assert not sobram, f"aceite que não casa com nada: {sorted(sobram)}"


def test_salto_novo_em_codigo_ja_aceito_reprova() -> None:
    aceito = {"dataset": "d", "coluna": "c", "dominio": "t", "codigo": "1"}
    salto = aceito | {"onde": "ba:1990+ ba:1991-"}
    lista = [aceito | {"onde": "ba:1990+", "motivo": "m"}]
    assert _aceite_dos_saltos([salto], lista) == (
        {("d", "c", "t", "1", "ba:1991-")},
        set(),
    )


def _anos(linhas: list[tuple[str, int, str, int]]) -> pl.DataFrame:
    return pl.DataFrame(linhas, schema=["uf", "ano", "valor", "n"], orient="row")


_OCUPACOES = conferir.Tabela(
    {"621": "Lavrador", "664": "Aquicultura", "634": "Floricultura", "000": "Ignorado"},
    3,
)


def test_salto_acusa_o_par_que_se_compensa() -> None:
    linhas = _anos(
        [("al", 1980, "621", 700), ("al", 1980, "664", 300), ("al", 1981, "621", 1000)]
    )
    achados = conferir.saltos(_ligacao(), _OCUPACOES, linhas)
    pares = {(x["uf"], x["codigo"], x["par"]) for x in achados}
    assert ("al", "664", "621") in pares
    assert ("*", "664", "621") in pares


def test_salto_ignora_preenchimento_e_ano_fora_do_periodo() -> None:
    linhas = _anos(
        [
            ("al", 1980, "621", 700),
            ("al", 1980, "664", 300),
            ("al", 1981, "621", 700),
            ("al", 1981, "664", 300),
            ("al", 1981, "000", 9000),
        ]
    )
    assert not conferir.saltos(_ligacao(), _OCUPACOES, linhas)
    antes = _anos([("al", 1983, "664", 900), ("al", 1984, "621", 900)])
    desde = conferir.Ligacao("d", "c", "dominio-x/t", None, None, "1984")
    assert not conferir.saltos(desde, _OCUPACOES, antes)


def test_salto_acusa_uso_local_em_poucos_anos() -> None:
    linhas = _anos(
        [("rs", a, "621", 9900) for a in (1984, 1985, 1986)]
        + [("sp", a, "621", 9900) for a in (1984, 1985, 1986)]
        + [("rs", 1985, "634", 130), ("rs", 1986, "634", 130)]
    )
    achados = conferir.saltos(_ligacao(), _OCUPACOES, linhas)
    achados_em = {(x["uf"], x["codigo"]) for x in achados}
    assert ("rs", "634") in achados_em
    assert {codigo for _, codigo in achados_em} == {"634"}


def test_ano_cortado_pelo_mes_fica_fora_do_salto() -> None:
    ligacao = conferir.Ligacao(
        "d", "c", "dominio-x/t", None, None, "1999-11", "2007-03"
    )
    assert conferir.anos_inteiros(ligacao) == (2000, 2006)


def test_autoctone_ligado_so_onde_cumpre_a_regra_escrita() -> None:
    linhas = [
        x.split("\t")
        for x in (_RAIZ / "scripts" / "mapa_dominios" / "autoctone.tsv")
        .read_text("utf-8")
        .splitlines()
        if x and not x.startswith(("#", "agravo\t"))
    ]
    passa = set()
    for agravo, desde, _, nao, mesma, diferentes, nao_entre, ligado in linhas:
        n, g, d, dn = (int(x) for x in (nao, mesma, diferentes, nao_entre))
        cumpre = n >= 100 and g <= 0.30 * n and dn >= 0.90 * d
        assert (ligado == "sim") == cumpre, agravo
        if cumpre:
            passa.add((f"sinan-{agravo}", desde))
    assert _anos_do_autoctone() == passa


def _anos_do_autoctone() -> set[tuple[str, str]]:
    """``(conjunto, desde)`` de cada ligação do autóctone nos contratos."""
    return {
        (dataset, desde)
        for dataset, coluna, dominio, _, _, desde, _ in _ligacoes_dos_contratos()
        if coluna == "codigo_autoctone" and dominio == "dominio-sinan/autoctone"
    }


def test_anos_sem_rotulo_no_meio_nao_escondem_o_salto() -> None:
    antes = conferir.Ligacao("d", "c", "dominio-x/t", None, None, "1979", "1979")
    depois = conferir.Ligacao("d", "c", "dominio-x/t", None, None, "1992", "1992")
    linhas = _anos([("al", 1979, "621", 900), ("al", 1992, "664", 900)])
    assert conferir.por_tabela([antes, depois]) == [[depois, antes]]
    achados = conferir.saltos(depois, _OCUPACOES, linhas, [depois, antes])
    assert {(x["codigo"], x["ano"], x["sinal"]) for x in achados} >= {
        ("621", 1992, "-"),
        ("664", 1992, "+"),
    }


def _periodos_por_coluna(dataset: str) -> dict[str, set[tuple[str, str, str]]]:
    periodos: dict[str, set[tuple[str, str, str]]] = {}
    for ds, coluna, dominio, _, _, desde, ate in _ligacoes_dos_contratos():
        if ds == dataset and (desde or ate):
            periodos.setdefault(coluna, set()).add((dominio, desde, ate))
    return periodos


@pytest.mark.parametrize("cid", ["cid09", "cid10"])
def test_recortes_dos_demais_obitos_sao_os_do_sim_do(cid: str) -> None:
    """Os conjuntos menores não têm volume para o detector: valem os anos do sim-do."""
    geral = _periodos_por_coluna(f"sim-do-{cid}")
    # colunas que o sim-do não tem: o número de filhos em leiaute antigo no CID-10
    if cid == "cid10":
        filhos = geral["filhos_vivos_codigo"]
        geral = {"filhos_vivos_legado": filhos, "filhos_mortos_legado": filhos} | geral
    conferidas = 0
    for conjunto in ("doext", "dofet", "doinf", "domat", "dorext"):
        for coluna, periodos in _periodos_por_coluna(f"sim-{conjunto}-{cid}").items():
            assert periodos == geral[coluna], (conjunto, coluna)
            conferidas += 1
    assert conferidas
