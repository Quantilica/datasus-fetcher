"""Tabelas de domínio do TabWin como datasets do lake (``dominio-*``).

Os pacotes de tabelas auxiliares (``TAB_SIA.zip``, ``TAB_SIH_199201-199712.zip``...)
trazem, para cada sistema, os arquivos ``.def`` (campos da fonte e as tabelas que os
decodificam), ``.cnv`` (código → categoria) e ``.dbf`` (cadastros e CID/CBO). Este
módulo lê os três (o ``.cnv`` está em :mod:`datasus_fetcher.lake_cnv`) e grava:

- ``dominio-<sistema>``: as tabelas próprias de cada sistema (``sia``, ``sih``, ``sim``,
  ``sinasc``, ``cnes``, ``ciha``, ``sinan``, ``cih``, ``cmd``, ``pce``, ``po``,
  ``resp``, ``siscolo``, ``sismama``, ``sisprenatal``), uma linha por código, tabela e
  vigência;
- ``dominio-comum``: as tabelas de conteúdo igual em mais de um sistema (lista fechada
  em ``dominios/comum.toml``, só do pacote vigente de cada sistema);
- ``dominio-colunas``: o vínculo coluna → tabela de domínio, gerado das chaves
  ``dominio`` dos contratos de colunas (:func:`frame_colunas`).

Ficam fora: a família territorial já coberta por ``base-territorial-conversao``
(``dominios/territorial.txt``) e as tabelas ``cir*`` (regiões de saúde), à espera de
decisão do dono; os dois entram na contagem de omitidas.

O esquema de linha é o do ADR de 25/12/2026 (item 2).
"""

from __future__ import annotations

import hashlib
import re
import tempfile
import tomllib
import unicodedata
import zipfile
from collections import Counter
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field, replace
from datetime import date, timedelta
from functools import cache
from importlib.resources import files
from pathlib import Path
from typing import Any

import polars as pl

from datasus_fetcher.lake_cnv import (
    CnvBinario,
    CnvLida,
    decodificar_linhas,
    ler_cnv,
)

SOURCE_ID = "datasus"
COMUM = "dominio-comum"
COLUNAS = "dominio-colunas"
#: Vínculo por período das colunas cujo código muda de sentido com o tempo.
EPOCAS = "dominio-epocas"
#: Datasets gerados dos contratos (sem tabela de domínio).
GERADOS: tuple[str, ...] = (COLUNAS, EPOCAS)
#: Chave do rodapé que diz do que um Parquet sem arquivo bruto foi gerado.
_GERADO_DE = "quantilica.generated_from"
PREFIXO = "dominio-"
#: Sistemas com ``dominio-<sistema>`` (ordem: a da prioridade de fonte do comum).
SISTEMAS: tuple[str, ...] = (
    "sia",
    "sih",
    "sim",
    "sinasc",
    "cnes",
    "ciha",
    "sinan",
    "cmd",
    "cih",
    "pce",
    "po",
    "resp",
    "siscolo",
    "sismama",
    "sisprenatal",
)
DATASETS: tuple[str, ...] = (
    COMUM,
    *GERADOS,
    *(f"{PREFIXO}{s}" for s in sorted(SISTEMAS)),
)
#: Datasets lidos dos pacotes (todos menos os gerados dos contratos).
DATASETS_DE_PACOTE: tuple[str, ...] = tuple(d for d in DATASETS if d not in GERADOS)

_PERIODO = re.compile(r"(\d{6})-(\d{6})")
_CIR = re.compile(r"^cir")
_CID_OU_ZEROS = re.compile(r"[A-Z]\d{2}[0-9X]?|0+")
_STAMP = re.compile(r"@\d{8}(?:T\d{6})?")
LIMITE_LINHAS_DBF = 1_000_000

SCHEMA: dict[str, Any] = {
    "tabela": pl.String,
    "tipo_tabela": pl.String,
    "codigo": pl.String,
    "rotulo": pl.String,
    "sequencia": pl.Int32,
    "nivel": pl.Int32,
    "ignorado": pl.Boolean,
    "data_inicio_vigencia": pl.Date,
    "data_fim_vigencia": pl.Date,
    "arquivo_origem": pl.String,
}
SCHEMA_COLUNAS: dict[str, Any] = {
    "dataset": pl.String,
    "coluna": pl.String,
    "nome_na_fonte": pl.String,
    "dominio_dataset": pl.String,
    "dominio_tabela": pl.String,
    "tipo_tabela": pl.String,
    "posicao": pl.Int32,
    "tamanho": pl.Int32,
    "principal": pl.Boolean,
}
SCHEMA_EPOCAS: dict[str, Any] = {
    **{k: v for k, v in SCHEMA_COLUNAS.items() if k != "principal"},
    "desde": pl.String,
    "ate": pl.String,
}


# -- dados versionados --------------------------------------------------------------


def _recurso(nome: str) -> str:
    return files("datasus_fetcher").joinpath("dominios", nome).read_text("utf-8")


@dataclass(frozen=True)
class Pacote:
    """Um pacote de tabelas auxiliares e a sua vigência."""

    sistema: str
    arquivo: str
    inicio: date | None
    fim: date | None
    prefixo: str = ""

    @property
    def vigente(self) -> bool:
        """O pacote corrente (fim nulo)."""
        return self.fim is None


def _data(texto: str | None) -> date | None:
    return date.fromisoformat(texto) if texto else None


@cache
def pacotes() -> dict[tuple[str, str], Pacote]:
    """Pacotes conhecidos, por ``(sistema, arquivo sem extensão nem carimbo)``."""
    dados = tomllib.loads(_recurso("pacotes.toml"))
    saida: dict[tuple[str, str], Pacote] = {}
    for item in dados["pacote"]:
        pacote = Pacote(
            item["sistema"],
            item["arquivo"].lower(),
            _data(item.get("inicio")),
            _data(item.get("fim")),
            item.get("prefixo", ""),
        )
        saida[(pacote.sistema, pacote.arquivo)] = pacote
    return saida


@cache
def excecoes() -> dict[str, Any]:
    """Exceções versionadas: ``tipo_tabela`` e ``ignorado`` por tabela (e código)."""
    return tomllib.loads(_recurso("excecoes.toml"))


@cache
def territoriais() -> frozenset[str]:
    """Tabelas já cobertas por ``base-territorial-conversao``."""
    linhas = _recurso("territorial.txt").splitlines()
    return frozenset(ln.strip() for ln in linhas if ln.strip() and ln[0] != "#")


@cache
def comuns() -> dict[str, str]:
    """Tabelas de ``dominio-comum`` e o sistema cujo pacote vigente é a fonte delas."""
    return dict(tomllib.loads(_recurso("comum.toml")).get("comum", {}))


@cache
def inicio_dos_comuns() -> dict[str, date | None]:
    """Início de vigência das tabelas comuns que valem antes do pacote de origem.

    A tabela comum serve a todos os sistemas que a têm igual: vale o menor início entre
    os pacotes vigentes deles, e nulo quando um deles não tem início.
    """
    dados = tomllib.loads(_recurso("comum.toml")).get("inicio", {})
    return {tabela: _data(texto) for tabela, texto in dados.items()}


@cache
def defs_do_mapa() -> dict[str, tuple[str, ...]]:
    """Os ``.def`` de cada dataset, por prioridade (``dominios/defs.toml``)."""
    dados = tomllib.loads(_recurso("defs.toml"))["datasets"]
    return {dataset: tuple(chaves) for dataset, chaves in dados.items()}


def pacote_de(path: Path) -> Pacote | None:
    """O pacote de um ZIP do bruto (``_auxiliar/<sistema>/<arquivo>@<carimbo>.zip``)."""
    if path.suffix.lower() != ".zip" or path.parent.parent.name != "_auxiliar":
        return None
    nome = _STAMP.sub("", path.stem).lower()
    return pacotes().get((path.parent.name, nome))


def is_dominio_zip(path: Path) -> bool:
    """Se o ZIP é um pacote de tabelas auxiliares que vira ``dominio-*``."""
    return pacote_de(path) is not None


def vigencia_do_nome(nome: str) -> tuple[date | None, date | None]:
    """Período ``AAAAMM-AAAAMM`` no nome do pacote histórico, ou ``(None, None)``."""
    m = _PERIODO.search(nome)
    if not m:
        return None, None
    ini, fim = m.groups()
    inicio = date(int(ini[:4]), int(ini[4:]), 1)
    ano, mes = int(fim[:4]), int(fim[4:])
    proximo = date(ano + (mes == 12), mes % 12 + 1, 1)
    return inicio, proximo - timedelta(days=1)


# -- ``.def`` -----------------------------------------------------------------------


@dataclass(frozen=True)
class DefCampo:
    """Uma linha ``S``, ``L``, ``C`` ou ``X`` do ``.def`` que aponta para uma tabela."""

    tipo: str
    rotulo: str
    campo: str
    posicao: int | None
    """Posição inicial no campo da fonte (1 = o código todo); ``None`` em ``.dbf``."""
    campo_descricao: str | None
    """Campo do ``.dbf`` que traz a descrição, nas tabelas ``.dbf``."""
    arquivo: str
    """Nome do arquivo da tabela, minúsculo, sem pasta."""
    arquivo_def: str


def _texto_def(raw: bytes) -> str:
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        return raw.decode("cp1252", errors="replace")


def nome_de_tabela(nome: str) -> str:
    """Nome de tabela (ou de arquivo de tabela) em minúsculas, sem acento nem espaço.

    O nome entra em ``dominio = "<dataset>/<tabela>"`` dos contratos, que só aceita
    ASCII: ``Raça.cnv`` vira ``raca``.
    """
    sem_acento = unicodedata.normalize("NFKD", nome.strip().lower())
    ascii_ = "".join(c for c in sem_acento if not unicodedata.combining(c))
    return ascii_.replace(" ", "_")


def ler_def(raw: bytes | str, nome: str = "") -> list[DefCampo]:
    """Os campos do ``.def`` que apontam para uma tabela (``.cnv`` ou ``.dbf``).

    A primeira letra da linha é o tipo; linha que começa por espaço, ``;`` ou letra
    desconhecida é comentário. A linha é ``<letra><rótulo>, <campo>, <posição ou campo
    de descrição>, <arquivo>``.
    """
    texto = raw if isinstance(raw, str) else _texto_def(raw)
    saida: list[DefCampo] = []
    for linha in re.split(r"\r\n|\n|\r", texto):
        if not linha or linha[0] not in "DLCSX":
            continue
        partes = [p.strip() for p in linha[1:].split(",")]
        if len(partes) < 4 or not partes[1] or not partes[3]:
            continue
        terceiro = partes[2]
        posicao = int(terceiro) if terceiro.isdigit() else None
        arquivo = nome_de_tabela(re.split(r"[\\/]", partes[3])[-1])
        if not arquivo.endswith((".cnv", ".dbf")):
            continue
        saida.append(
            DefCampo(
                linha[0],
                partes[0],
                partes[1].upper(),
                posicao,
                None if posicao is not None else terceiro.upper() or None,
                arquivo,
                nome,
            )
        )
    return saida


# -- classificação ------------------------------------------------------------------


def classificar_tipo(cnv: CnvLida) -> str:
    """``rotulo`` ou ``agrupamento`` de uma tabela ``.cnv``.

    Heurística da Fase 0, sobre as categorias específicas (sem a pega-tudo nem a de
    "ignorado"): rótulo se ao menos 90% têm um só código; agrupamento se no máximo 50%.
    Mapa hierárquico (níveis ou marcadores regionais) é agrupamento. O intermediário
    (ambíguo) vira agrupamento, salvo exceção versionada em ``excecoes.toml``; tabela
    de uma categoria específica ou menos usa todas as categorias e, sem nenhuma, é
    rótulo.
    """
    forcado = excecoes().get("tipo_tabela", {}).get(cnv.tabela)
    if forcado:
        return str(forcado)
    if cnv.hierarquica:
        return "agrupamento"
    especificas = [c for c in cnv.categorias if not c.pega_tudo and not c.ignorado]
    if len(especificas) <= 1:
        especificas = [c for c in cnv.categorias if not c.pega_tudo]
    if not especificas:
        return "rotulo"
    unicas = sum(1 for c in especificas if c.n_codigos <= 1)
    fracao = unicas / len(especificas)
    return "rotulo" if fracao >= 0.9 else "agrupamento"


def _omitir(tabela: str, codigo: str, rotulo: str) -> bool:
    """Se a linha sai da tabela: rótulo de buraco sobre um código de CID ou só zeros."""
    padrao = excecoes().get("omitir_cid", {}).get(tabela)
    return bool(
        padrao
        and re.fullmatch(padrao, rotulo)
        and _CID_OU_ZEROS.fullmatch(codigo.upper())
    )


def _ignorado(tabela: str, codigo: str | None, base: bool) -> bool:
    regras = excecoes().get("ignorado", {})
    for chave in (f"{tabela}:{codigo or ''}", f"{tabela}:*"):
        if chave in regras:
            return bool(regras[chave])
    return base


# -- tabelas lidas ------------------------------------------------------------------


@dataclass
class TabelaDominio:
    """Uma tabela de domínio lida de um pacote (antes de escolher o dataset)."""

    tabela: str
    fonte: str
    origem: str
    tipo_tabela: str
    linhas: list[tuple[str | None, str, int, int, bool]]
    avisos: Counter[str] = field(default_factory=Counter)
    assinatura: str = ""
    campo_descricao: str | None = None
    largura: int | None = None
    """Largura ``W`` do código (cabeçalho do ``.cnv``); ``None`` em ``.dbf``."""
    fim: date | None = None
    """Fim de vigência próprio, quando a tabela vale menos que o pacote."""

    def contagem(self) -> int:
        """Quantas linhas (códigos) a tabela tem."""
        return len(self.linhas)


def _assinatura(linhas: Iterable[tuple[str | None, str, int, int, bool]]) -> str:
    """Conteúdo normalizado: código → descrição sem acento, caixa nem espaço."""
    from datasus_fetcher.lake_cnv import _normalizar

    itens = sorted((c or "", _normalizar(r)) for c, r, *_ in linhas)
    return hashlib.sha1(repr(itens).encode()).hexdigest()  # noqa: S324


def tabela_de_cnv(raw: bytes, tabela: str, origem: str) -> TabelaDominio:
    """Tabela de domínio a partir dos bytes de um ``.cnv``."""
    cnv = ler_cnv(raw, tabela)
    linhas = [
        (cod, desc, seq, nivel, _ignorado(tabela, cod, ign))
        for cod, seq, desc, nivel, ign in cnv.linhas
    ]
    return TabelaDominio(
        tabela,
        "cnv",
        origem,
        classificar_tipo(cnv),
        linhas,
        Counter(cnv.avisos),
        _assinatura(linhas),
        largura=cnv.largura,
    )


def _rotulos_de_dbf(valores: list[Any]) -> list[str]:
    """Descrições de um ``.dbf``, com o CP850 lido como Windows-1252 refeito.

    O cabeçalho do ``.dbf`` nem sempre diz a página de código certa (``C¢lera`` no
    ``CID10.DBF`` do CMD).
    """
    textos = ["" if v is None else str(v).strip() for v in valores]
    brutos: list[bytes] = []
    for texto in textos:
        for pagina in ("cp1252", "latin-1"):
            try:
                brutos.append(texto.encode(pagina))
                break
            except UnicodeEncodeError:
                continue
        else:
            return textos  # já traz caractere de fora do Windows-1252: nada a refazer
    return decodificar_linhas(brutos)[0]


def tabela_de_dbf(
    caminho: Path,
    tabela: str,
    origem: str,
    campo_descricao: str,
    campo_codigo: str | None = None,
) -> TabelaDominio | None:
    """Tabela de domínio de um ``.dbf``; o código é o 1º campo (ou ``campo_codigo``).

    Devolve ``None`` se o campo de descrição que o ``.def`` aponta não existe no
    arquivo. Linhas sem código saem; código repetido vale pela primeira ocorrência.
    """
    from datasus_fetcher import reader

    quadro = reader.read_dbf(caminho)
    if "_deleted" in quadro.columns:
        quadro = quadro.filter(~pl.col("_deleted")).drop("_deleted")
    colunas = {c.upper(): c for c in quadro.columns}
    if not colunas or campo_descricao.upper() not in colunas:
        return None
    codigo = colunas[campo_codigo.upper()] if campo_codigo else quadro.columns[0]
    descricao = colunas[campo_descricao.upper()]
    rotulos = _rotulos_de_dbf(quadro[descricao].to_list())
    avisos: Counter[str] = Counter()
    linhas: list[tuple[str | None, str, int, int, bool]] = []
    vistos: set[str] = set()
    for i, (cod, rotulo) in enumerate(
        zip(quadro[codigo].to_list(), rotulos, strict=True), 1
    ):
        cod_txt = None if cod is None else str(cod).strip()
        if not cod_txt:
            avisos["dbf_sem_codigo"] += 1
            continue
        if cod_txt in vistos:
            avisos["codigo_repetido"] += 1
            continue
        vistos.add(cod_txt)
        if _omitir(tabela, cod_txt, rotulo):
            avisos["cid_sem_rotulo_omitido"] += 1
            continue
        linhas.append((cod_txt, rotulo, i, 0, _ignorado(tabela, cod_txt, False)))
    return TabelaDominio(
        tabela,
        "dbf",
        origem,
        "rotulo",
        linhas,
        avisos,
        _assinatura(linhas),
        campo_descricao.upper(),
    )


def _particao_uf(stem: str, todos: set[str]) -> bool:
    """Se ``stem`` é a fatia de uma UF de uma tabela cujo nacional (``br``) existe."""
    return (
        len(stem) > 2
        and stem[-2:] != "br"
        and stem[:-2] + "br" in todos
        and re.fullmatch(r"[a-z]{2}", stem[-2:]) is not None
    )


def ler_pacote(path: Path) -> tuple[list[TabelaDominio], Counter[str]]:
    """Todas as tabelas de um ZIP de tabelas auxiliares.

    Returns:
        As tabelas (``.cnv`` e os ``.dbf`` que um ``.def`` do pacote aponta) e os
        avisos do pacote: ``cnv_binario``, ``dbf_particao_uf_omitida``,
        ``nome_repetido_diferente`` e afins.
    """
    pacote_avisos: Counter[str] = Counter()
    tabelas: dict[str, TabelaDominio] = {}
    with zipfile.ZipFile(path) as zf:
        membros = [i for i in zf.infolist() if not i.is_dir()]
        campos: dict[str, Counter[str]] = {}
        for info in membros:
            if info.filename.lower().endswith(".def"):
                for c in ler_def(zf.read(info), info.filename):
                    if c.campo_descricao and c.arquivo.endswith(".dbf"):
                        campos.setdefault(c.arquivo, Counter())[c.campo_descricao] += 1
        dbfs = {
            nome_de_tabela(Path(i.filename).stem)
            for i in membros
            if _sufixo(i.filename) == ".dbf"
        }
        for info in membros:
            sufixo = _sufixo(info.filename)
            stem = nome_de_tabela(Path(info.filename).stem)
            origem = f"{path.name}!{info.filename}"
            if sufixo == ".cnv":
                try:
                    nova = tabela_de_cnv(zf.read(info), stem, origem)
                except CnvBinario:
                    pacote_avisos["cnv_binario"] += 1
                    continue
            elif sufixo == ".dbf" and f"{stem}.dbf" in campos:
                if _particao_uf(stem, dbfs):
                    pacote_avisos["dbf_particao_uf_omitida"] += 1
                    continue
                nova = _ler_dbf_do_zip(zf, info, stem, origem, campos[f"{stem}.dbf"])
                if nova is None:
                    pacote_avisos["dbf_sem_campo_de_descricao"] += 1
                    continue
            else:
                continue
            _guardar(tabelas, nova, info.filename, pacote_avisos)
    return list(tabelas.values()), pacote_avisos


def _sufixo(nome: str) -> str:
    return Path(nome).suffix.lower()


def _ler_dbf_do_zip(
    zf: zipfile.ZipFile,
    info: zipfile.ZipInfo,
    stem: str,
    origem: str,
    campos: Counter[str],
) -> TabelaDominio | None:
    with tempfile.TemporaryDirectory(prefix="dominio-dbf-") as tmp:
        destino = Path(tmp) / f"{stem}.dbf"
        destino.write_bytes(zf.read(info))
        return tabela_de_dbf(destino, stem, origem, campos.most_common(1)[0][0])


def _guardar(
    tabelas: dict[str, TabelaDominio],
    nova: TabelaDominio,
    membro: str,
    avisos: Counter[str],
) -> None:
    """Guarda a tabela; nome repetido no pacote (outra pasta) só vale se for igual."""
    atual = tabelas.get(nova.tabela)
    if atual is None:
        tabelas[nova.tabela] = nova
        return
    if atual.assinatura == nova.assinatura:
        avisos["nome_repetido_igual"] += 1
        return
    avisos["nome_repetido_diferente"] += 1
    pasta = Path(membro).parent.name.lower() or "raiz"
    nova.tabela = f"{pasta}_{nova.tabela}"
    tabelas.setdefault(nova.tabela, nova)


# -- datasets -----------------------------------------------------------------------


@dataclass
class Destino:
    """Para onde vai cada tabela de um pacote e o que ficou de fora."""

    por_dataset: dict[str, list[TabelaDominio]] = field(default_factory=dict)
    omitidas: Counter[str] = field(default_factory=Counter)


@cache
def proprias() -> dict[str, Any]:
    """Tabelas nossas (``dominios/proprias.toml``): conteúdo e fonte do rótulo."""
    return tomllib.loads(_recurso("proprias.toml"))


PREFIXO_PROPRIA = "quantilica_"


def _propria(nome: str, fonte: str, linhas: list[tuple[str, str]]) -> TabelaDominio:
    return TabelaDominio(
        f"{PREFIXO_PROPRIA}{nome}",
        "quantilica",
        f"tabela própria Quantilica: {fonte}",
        "rotulo",
        [
            (codigo, rotulo, i, 0, rotulo == "Ignorado")
            for i, (codigo, rotulo) in enumerate(linhas, 1)
        ],
    )


def _linhas_numfilh(d: dict[str, Any]) -> list[tuple[str, str]]:
    linhas = [("00", d["nenhum"]), ("01", "1 filho")]
    linhas += [(f"{n:02d}", f"{n} filhos") for n in range(2, d["maximo"] + 1)]
    acima = range(d["maximo"] + 1, d["teto"] + 1)
    linhas += [(f"{n:02d}", d["acima"]) for n in acima]
    return [*linhas, (d["ignorado"], "Ignorado")]


def _linhas_tsv(arquivo: str) -> list[tuple[str, str]]:
    """``(codigo, rotulo)`` de uma tabela própria gerada (TSV com ``#`` e cabeçalho)."""
    linhas = [x for x in _recurso(arquivo).splitlines() if not x.startswith("#")]
    return [(x.split("\t")[0], x.split("\t")[1]) for x in linhas[1:]]


def tabelas_proprias(
    pacote: Pacote, tabelas: list[TabelaDominio]
) -> list[TabelaDominio]:
    """As tabelas ``quantilica_*`` que saem junto do pacote vigente de um sistema."""
    saida: list[TabelaDominio] = []
    for nome, d in proprias().items():
        if (pacote.sistema, pacote.arquivo) != (d["sistema"], d["pacote"].lower()):
            continue
        if nome == "numfilh":
            saida.append(_propria(nome, d["fonte"], _linhas_numfilh(d)))
        elif nome == "momento_obito":
            saida.append(_propria(nome, d["fonte"], list(d["codigos"].items())))
        elif nome == "ocupacao":
            saida.append(_propria(nome, d["fonte"], _linhas_tsv(d["arquivo"])))
        elif "excluir" in d:
            base = next((x for x in tabelas if x.tabela == d["base"]), None)
            if base is None:
                continue
            fonte = f"{base.origem}, {d['fonte']}"
            linhas = [x for x in base.linhas if x[0] not in d["excluir"]]
            fim = date.fromisoformat(d["fim"]) if "fim" in d else None
            tabela = d.get("tabela", nome)
            saida.append(replace(_propria(tabela, fonte, []), linhas=linhas, fim=fim))
        elif nome == "gestao":
            base = next((x for x in tabelas if x.tabela == d["base"]), None)
            if base is None:
                continue
            uf = {
                f"{codigo}0000": f"{d['rotulo_uf']}{estado}"
                for codigo, estado in d["uf"].items()
            }
            linhas = [x for x in base.linhas if x[0] not in uf]
            inicio = max((x[2] for x in linhas), default=0)
            linhas += [
                (codigo, rotulo, inicio + i, 0, False)
                for i, (codigo, rotulo) in enumerate(uf.items(), 1)
            ]
            saida.append(
                replace(
                    _propria(nome, d["fonte"], []),
                    linhas=linhas,
                )
            )
    return saida


def escolher_destino(pacote: Pacote, tabelas: list[TabelaDominio]) -> Destino:
    """Separa as tabelas de um pacote em ``dominio-comum`` e ``dominio-<sistema>``."""
    destino = Destino()
    lista_comum = comuns()
    for t in [*tabelas, *tabelas_proprias(pacote, tabelas)]:
        if t.tabela in territoriais():
            destino.omitidas["territorial"] += 1
        elif _CIR.match(t.tabela):
            destino.omitidas["cir_pendente"] += 1
        elif pacote.vigente and t.tabela in lista_comum:
            if lista_comum[t.tabela] == pacote.sistema:
                destino.por_dataset.setdefault(COMUM, []).append(t)
            else:
                destino.omitidas["em_comum_de_outro_sistema"] += 1
        else:
            if pacote.prefixo:
                # Segundo pacote vigente do sistema: o prefixo evita (tabela, código)
                # repetido com o primeiro (ex.: SINAN online x SINAN Net).
                t = replace(t, tabela=f"{pacote.prefixo}{t.tabela}")
            nome = f"{PREFIXO}{pacote.sistema}"
            destino.por_dataset.setdefault(nome, []).append(t)
    return destino


def frame_dominio(
    tabelas: Iterable[TabelaDominio], pacote: Pacote, *, comum: bool = False
) -> pl.DataFrame:
    """Linhas do esquema do ADR para as tabelas de um pacote.

    Com ``comum`` (``dominio-comum``) o início é o de :func:`inicio_dos_comuns`.
    """
    inicios = inicio_dos_comuns() if comum else {}
    colunas: dict[str, list[Any]] = {nome: [] for nome in SCHEMA}
    for t in tabelas:
        inicio = inicios.get(t.tabela, pacote.inicio)
        for codigo, rotulo, sequencia, nivel, ignorado in t.linhas:
            colunas["tabela"].append(t.tabela)
            colunas["tipo_tabela"].append(t.tipo_tabela)
            colunas["codigo"].append(codigo)
            colunas["rotulo"].append(rotulo or None)
            colunas["sequencia"].append(sequencia)
            colunas["nivel"].append(nivel)
            colunas["ignorado"].append(ignorado)
            colunas["data_inicio_vigencia"].append(inicio)
            colunas["data_fim_vigencia"].append(t.fim or pacote.fim)
            colunas["arquivo_origem"].append(t.origem)
    return pl.DataFrame(colunas, schema=SCHEMA)


def wants_dominio(dataset_id: str, datasets: set[str] | None) -> bool:
    """Se o pedido de ``convert`` inclui o dataset de domínio."""
    return datasets is None or dataset_id in datasets


def _resolver_pacote(path: Path) -> Pacote:
    pacote = pacote_de(path)
    assert pacote is not None
    return pacote


def convert_dominio_zips(
    zips: list[Path],
    writer_for: Callable[[str, list[str]], Any],
    result: Any,
    converter: str,
    contrato_de: Callable[[str], Any],
    datasets: set[str] | None = None,
    relatorio: dict[str, Any] | None = None,
) -> None:
    """Converte os ZIPs de tabelas auxiliares nos datasets ``dominio-*``.

    Cada ZIP vira um Parquet em cada dataset de destino (chave = nome do ZIP sem
    carimbo), então o ``sha256`` do ZIP decide o pulo como nos demais. As versões
    anteriores do mesmo ZIP já vieram filtradas por quem chama.

    Args:
        zips: ZIPs vigentes (um por pacote) de ``_auxiliar/<sistema>/``.
        writer_for: Devolve o ``LakeWriter`` de um dataset com as chaves dadas.
        result: ``ConvertResult`` do conversor (contagens e erros).
        converter: Carimbo do conversor para o rodapé.
        contrato_de: Devolve o contrato de colunas de um dataset.
        datasets: Ids pedidos a ``convert`` (None: todos).
        relatorio: Se dado, recebe por ZIP as contagens e avisos (para o ensaio).
    """
    for path in zips:
        pacote = _resolver_pacote(path)
        alvos = [d for d in _alvos_possiveis(pacote) if wants_dominio(d, datasets)]
        if not alvos:
            continue
        chave = _STAMP.sub("", path.stem).lower()
        try:
            if _tudo_em_dia(path, chave, alvos, writer_for, contrato_de):
                result.skipped += len(alvos)
                continue
            tabelas, avisos = ler_pacote(path)
            destino = escolher_destino(pacote, tabelas)
            if relatorio is not None:
                relatorio[path.name] = (destino, avisos, tabelas)
            for dataset_id in alvos:
                _gravar(
                    dataset_id,
                    destino.por_dataset.get(dataset_id, []),
                    pacote,
                    path,
                    chave,
                    writer_for,
                    contrato_de,
                    converter,
                    result,
                )
        except Exception as exc:  # noqa: BLE001 - registra e segue
            mensagem = str(exc).strip()
            result.errors.append(
                f"{path.name}: {mensagem.splitlines()[0] if mensagem else repr(exc)}"
            )


def _alvos_possiveis(pacote: Pacote) -> list[str]:
    alvos = [f"{PREFIXO}{pacote.sistema}"]
    if pacote.vigente:
        alvos.append(COMUM)
    return alvos


def _tudo_em_dia(
    path: Path,
    chave: str,
    alvos: list[str],
    writer_for: Callable[[str, list[str]], Any],
    contrato_de: Callable[[str], Any],
) -> bool:
    return all(
        writer_for(d, []).is_current(path, file_key_name=chave, contract=contrato_de(d))
        for d in alvos
    )


def _gravar(  # noqa: PLR0913
    dataset_id: str,
    tabelas: list[TabelaDominio],
    pacote: Pacote,
    path: Path,
    chave: str,
    writer_for: Callable[[str, list[str]], Any],
    contrato_de: Callable[[str], Any],
    converter: str,
    result: Any,
) -> None:
    quadro = frame_dominio(tabelas, pacote, comum=dataset_id == COMUM)
    escrito = writer_for(dataset_id, []).write_polars(
        quadro,
        path,
        file_key_name=chave,
        contract=contrato_de(dataset_id),
        converter=converter,
    )
    if escrito.status == "skipped":
        result.skipped += 1
    else:
        result.converted += 1


# -- dominio-colunas ----------------------------------------------------------------


def _separar_dominio(dominio: str) -> tuple[str, str]:
    """``<dataset>/<tabela>`` do contrato; só vale dataset no esquema de domínio."""
    dataset, _, tabela = dominio.partition("/")
    if dataset not in DATASETS or dataset in GERADOS or not tabela:
        raise ValueError(
            f"dominio {dominio!r} fora do esquema de dominio "
            "(use dominio-comum ou dominio-<sistema>)"
        )
    return dataset, tabela


TiposDeTabela = dict[tuple[str, str], str]
"""``(dataset de domínio, tabela)`` → ``tipo_tabela`` real, como está no lake."""


def linhas_colunas(
    dataset_id: str, contrato: Any, tipos: TiposDeTabela | None = None
) -> list[tuple[Any, ...]]:
    """Linhas de ``dominio-colunas`` de um contrato de colunas.

    Cada coluna com ``dominio`` gera uma linha principal; cada item de
    ``dominios_agrupamento``, uma linha ``principal = False``. Coluna sem ``dominio``
    não gera linha. O ``tipo_tabela`` é o REAL da tabela de destino (``tipos``,
    lido do dataset de domínio): a tabela de ``dominio`` pode ser ``agrupamento``
    (hierárquica, ambígua, CID); sem a tabela nos ``tipos``, fica nulo.
    """
    tipos = tipos or {}
    saida: list[tuple[Any, ...]] = []
    for campo in contrato.fields:
        dominio = getattr(campo, "dominio", None)
        agrupamentos = getattr(campo, "dominios_agrupamento", ()) or ()
        fonte = campo.nome_na_fonte
        nome_fonte = fonte[0] if fonte else campo.name
        posicao = getattr(campo, "dominio_posicao", None)
        tamanho = getattr(campo, "dominio_tamanho", None)
        if dominio:
            ds, tabela = _separar_dominio(dominio)
            saida.append(
                (dataset_id, campo.name, nome_fonte, ds, tabela,
                 tipos.get((ds, tabela)), posicao, tamanho, True)
            )  # fmt: skip
        for agrupamento in agrupamentos:
            ds, tabela = _separar_dominio(agrupamento)
            saida.append(
                (dataset_id, campo.name, nome_fonte, ds, tabela,
                 tipos.get((ds, tabela)), posicao, tamanho, False)
            )  # fmt: skip
    return saida


def linhas_epocas(
    dataset_id: str, contrato: Any, tipos: TiposDeTabela | None = None
) -> list[tuple[Any, ...]]:
    """Linhas de ``dominio-epocas`` de um contrato: uma por período da coluna."""
    tipos = tipos or {}
    saida: list[tuple[Any, ...]] = []
    for campo in contrato.fields:
        fonte = campo.nome_na_fonte
        for epoca in getattr(campo, "dominios_por_epoca", ()) or ():
            ds, tabela = _separar_dominio(epoca.dominio)
            saida.append(
                (dataset_id, campo.name, fonte[0] if fonte else campo.name, ds, tabela,
                 tipos.get((ds, tabela)),
                 getattr(campo, "dominio_posicao", None),
                 getattr(campo, "dominio_tamanho", None),
                 epoca.desde, epoca.ate)
            )  # fmt: skip
    return saida


def _quadro(
    linhas_de: Callable[..., list[tuple[Any, ...]]],
    esquema: dict[str, Any],
    contratos: Iterable[tuple[str, Any]],
    tipos: TiposDeTabela | None,
) -> pl.DataFrame:
    linhas: list[tuple[Any, ...]] = []
    for dataset_id, contrato in sorted(contratos, key=lambda x: x[0]):
        linhas.extend(linhas_de(dataset_id, contrato, tipos))
    dados = {c: [linha[i] for linha in linhas] for i, c in enumerate(esquema)}
    return pl.DataFrame(dados, schema=esquema)


def frame_epocas(
    contratos: Iterable[tuple[str, Any]], tipos: TiposDeTabela | None = None
) -> pl.DataFrame:
    """``dominio-epocas`` a partir de ``(dataset, contrato)``."""
    return _quadro(linhas_epocas, SCHEMA_EPOCAS, contratos, tipos)


def frame_colunas(
    contratos: Iterable[tuple[str, Any]], tipos: TiposDeTabela | None = None
) -> pl.DataFrame:
    """``dominio-colunas`` a partir de ``(dataset, contrato)``.

    Funciona com zero ou mais colunas mapeadas: sem nenhuma, volta vazio com o
    esquema certo.
    """
    return _quadro(linhas_colunas, SCHEMA_COLUNAS, contratos, tipos)


def _quadro_gravado(
    dataset_dir: Path, dataset_id: str, esquema: dict[str, Any]
) -> pl.DataFrame | None:
    """O ``dataset_id`` gerado já no lake (sem a coluna ``_origem``), ou ``None``.

    Arquivo sem ``quantilica.generated_from`` no rodapé também dá ``None``: sem a
    declaração a auditoria do lake o reprova, então ele é regravado.
    """
    arquivos = sorted(dataset_dir.rglob(f"{dataset_id}*.parquet"))
    if not arquivos:
        return None
    try:
        if any(not pl.read_parquet_metadata(a).get(_GERADO_DE) for a in arquivos):
            return None
        return pl.concat([pl.read_parquet(a) for a in arquivos]).select(list(esquema))
    except Exception:  # noqa: BLE001 - arquivo ilegível: regrava
        return None


def _tipos_no_lake(
    writer_for: Callable[[str, list[str]], Any], contratos: list[tuple[str, Any]]
) -> TiposDeTabela:
    """``tipo_tabela`` das tabelas citadas pelos contratos, lido dos ``dominio-*``.

    Vale o tipo da vigência corrente (fim nulo); sem ela, o de qualquer vigência.
    """
    alvos: set[str] = set()
    for _, contrato in contratos:
        for campo in contrato.fields:
            for chave in (
                getattr(campo, "dominio", None),
                *(getattr(campo, "dominios_agrupamento", ()) or ()),
                *(e.dominio for e in getattr(campo, "dominios_por_epoca", ()) or ()),
            ):
                if chave:
                    alvos.add(_separar_dominio(chave)[0])
    tipos: TiposDeTabela = {}
    for dataset_id in sorted(alvos):
        arquivos = sorted(writer_for(dataset_id, []).dataset_dir.rglob("*.parquet"))
        if not arquivos:
            continue
        quadro = pl.concat(
            [
                pl.read_parquet(
                    a, columns=["tabela", "tipo_tabela", "data_fim_vigencia"]
                )
                for a in arquivos
            ]
        ).sort(pl.col("data_fim_vigencia").is_not_null(), maintain_order=True)
        for tabela, tipo in quadro.select("tabela", "tipo_tabela").iter_rows():
            tipos.setdefault((dataset_id, tabela), tipo)
    return tipos


def convert_colunas(
    writer_for: Callable[[str, list[str]], Any],
    result: Any,
    converter: str,
    contrato_de: Callable[[str], Any],
    dataset_ids: Iterable[str],
) -> None:
    """Gera ``dominio-colunas`` e ``dominio-epocas`` e grava o que mudou."""
    contratos = []
    for dataset_id in sorted(set(dataset_ids)):
        try:
            contratos.append((dataset_id, contrato_de(dataset_id)))
        except FileNotFoundError:
            continue  # dataset sem contrato de colunas: sem colunas mapeadas
    tipos = _tipos_no_lake(writer_for, contratos)
    for dataset_id, montar, esquema in (
        (COLUNAS, frame_colunas, SCHEMA_COLUNAS),
        (EPOCAS, frame_epocas, SCHEMA_EPOCAS),
    ):
        quadro = montar(contratos, tipos)
        escritor = writer_for(dataset_id, [])
        atual = _quadro_gravado(escritor.dataset_dir, dataset_id, esquema)
        if atual is not None and atual.equals(quadro):
            result.skipped += 1
            continue
        escritor.write_polars(
            quadro,
            None,
            file_key_name=dataset_id,
            contract=contrato_de(dataset_id),
            converter=converter,
            generated_from="contratos",
        )
        result.converted += 1


# -- mapa coluna → domínio (proposta e auditoria contra o ``.def``) -----------------


@dataclass(frozen=True)
class Proposta:
    """Sugestão de domínio para uma coluna do contrato (para revisão humana)."""

    dataset: str
    coluna: str
    nome_na_fonte: str
    def_arquivo: str
    dominio: str
    """``<dataset de domínio>/<tabela>``; vazio se o ``.def`` não decodifica o campo."""
    tipo_tabela: str
    posicao: int | None
    agrupamentos: tuple[str, ...]
    outras: int
    tamanho: int | None = None
    """Largura ``W`` do ``.cnv`` quando o ``.def`` dá a posição e não o tamanho."""
    externos: tuple[str, ...] = ()
    """Alvos fora do esquema de domínio (``<dataset>/<tabela>``), só para revisão."""


def dataset_do_dominio(tabela: str, sistema: str, *, vigente: bool = True) -> str:
    """Dataset onde a tabela está (ou deveria estar): comum, do sistema ou outro.

    ``dominio-comum`` só tem tabela de pacote vigente; a de pacote encerrado
    (``vigente=False``) fica no domínio do sistema.
    """
    externo = excecoes().get("alvo_externo", {}).get(tabela)
    if externo:
        return str(externo)
    if tabela in territoriais():
        return "base-territorial-conversao"
    if _CIR.match(tabela):
        return "cir-pendente"
    if vigente and comuns().get(tabela) is not None:
        return COMUM
    return f"{PREFIXO}{sistema}"


def _def_de_pacote_vigente(arquivo_def: str, sistema: str) -> bool:
    """Se o ``.def`` (``<pacote>/<arquivo>``) é de um pacote vigente do sistema."""
    pacote, barra, _ = arquivo_def.partition("/")
    achado = pacotes().get((sistema, pacote)) if barra else None
    return achado is None or achado.vigente


def campos_por_def(campos: Iterable[DefCampo]) -> dict[str, dict[str, list[DefCampo]]]:
    """Campos de vários ``.def``: ``{arquivo .def: {campo da fonte: [linhas]}}``."""
    saida: dict[str, dict[str, list[DefCampo]]] = {}
    for c in campos:
        saida.setdefault(c.arquivo_def, {}).setdefault(c.campo, []).append(c)
    return saida


def escolher_def(
    fontes: set[str], por_def: dict[str, dict[str, list[DefCampo]]]
) -> str | None:
    """O ``.def`` que mais campos do contrato cobre (empate: o de nome menor)."""
    melhor = max(
        por_def,
        key=lambda d: (len(fontes & set(por_def[d])), -len(d)),
        default=None,
    )
    if melhor is None or not fontes & set(por_def[melhor]):
        return None
    return melhor


def campos_do_dataset(
    dataset_id: str, contrato: Any, campos: Iterable[DefCampo]
) -> dict[str, list[DefCampo]]:
    """``{campo da fonte: linhas do .def que vale para ele}`` num dataset.

    Com o dataset em ``defs.toml`` (e ``arquivo_def`` no formato
    ``<pacote>/<arquivo>``), cada campo vale pelo primeiro ``.def`` da lista que o traz.
    Fora dele, vale o ``.def`` que mais campos do contrato cobre.
    """
    por_def = campos_por_def(campos)
    chaves = [c for c in defs_do_mapa().get(dataset_id, ()) if c in por_def]
    if not chaves:
        fontes = {f for c in contrato.fields for f in _fontes_da_coluna(c)}
        escolhido = escolher_def(fontes, por_def)
        chaves = [escolhido] if escolhido else []
    saida: dict[str, list[DefCampo]] = {}
    for chave in chaves:
        for campo, linhas in por_def[chave].items():
            saida.setdefault(campo, linhas)
    return saida


def _fontes_da_coluna(campo: Any) -> list[str]:
    fontes = getattr(campo, "nome_na_fonte", None) or ()
    return [str(f).upper() for f in fontes]


def propor_mapa(
    dataset_id: str,
    contrato: Any,
    campos: Iterable[DefCampo],
    sistema: str,
    tipos: dict[str, str],
    larguras: dict[str, int] | None = None,
) -> list[Proposta]:
    """Sugere ``dominio`` e ``dominios_agrupamento`` por coluna, pelo ``.def``.

    Cruza o ``nome_na_fonte`` de cada coluna com os campos dos ``.def`` do dataset
    (:func:`campos_do_dataset`). Entre as tabelas do campo vale a primeira de tipo
    ``rotulo`` (linha ``S`` antes de ``L``), e as de ``agrupamento`` viram
    ``dominios_agrupamento``.

    Args:
        dataset_id: Dataset do contrato.
        contrato: Contrato de colunas (``fields`` com ``name`` e ``nome_na_fonte``).
        campos: Linhas dos ``.def`` do sistema (:func:`ler_def`).
        sistema: Sistema dono do ``.def`` (define o ``dominio-<sistema>``).
        tipos: ``tipo_tabela`` por nome de tabela (de :func:`ler_pacote`).

    Returns:
        Uma proposta por coluna que o ``.def`` decodifica, na ordem do contrato.
    """
    do_dataset = campos_do_dataset(dataset_id, contrato, campos)
    saida: list[Proposta] = []
    for coluna in contrato.fields:
        for fonte in _fontes_da_coluna(coluna):
            linhas = do_dataset.get(fonte)
            if not linhas:
                continue
            saida.append(
                _proposta(
                    dataset_id, coluna, fonte, linhas, sistema, tipos, larguras or {}
                )
            )
            break
    return saida


def eh_dominio(dataset: str) -> bool:
    """Se o dataset está no esquema de domínio (e pode ser alvo de ``dominio``)."""
    return dataset in DATASETS and dataset != COLUNAS


def _proposta(
    dataset_id: str,
    coluna: Any,
    fonte: str,
    linhas: list[DefCampo],
    sistema: str,
    tipos: dict[str, str],
    larguras: dict[str, int],
) -> Proposta:
    ordem = sorted(linhas, key=lambda c: "SLCXD".index(c.tipo))
    vistos: list[DefCampo] = []
    for c in ordem:
        if all(c.arquivo != v.arquivo for v in vistos):
            vistos.append(c)

    def tabela(c: DefCampo) -> str:
        return c.arquivo.rsplit(".", 1)[0]

    def alvo(c: DefCampo) -> str:
        vigente = _def_de_pacote_vigente(c.arquivo_def, sistema)
        dataset = dataset_do_dominio(tabela(c), sistema, vigente=vigente)
        return f"{dataset}/{tabela(c)}"

    def rotulo_do(c: DefCampo) -> bool:
        return tipos.get(tabela(c), "rotulo") == "rotulo"

    # município, território e outras fontes têm esquema próprio: não são ``dominio``
    internos = [c for c in vistos if eh_dominio(alvo(c).partition("/")[0])]
    externos = tuple(alvo(c) for c in vistos if c not in internos)
    if not internos:
        return Proposta(
            dataset_id, coluna.name, fonte, vistos[0].arquivo_def, "", "",
            vistos[0].posicao, (), 0, None, externos,
        )  # fmt: skip
    principais = [c for c in internos if rotulo_do(c)] or internos
    principal = principais[0]
    agrupamentos = tuple(
        alvo(c) for c in internos if not rotulo_do(c) and c is not principal
    )
    nome = tabela(principal)
    tamanho = larguras.get(nome) if principal.posicao is not None else None
    return Proposta(
        dataset_id,
        coluna.name,
        fonte,
        principal.arquivo_def,
        alvo(principal),
        tipos.get(nome, "rotulo"),
        principal.posicao,
        agrupamentos,
        len(internos) - 1 - len(agrupamentos),
        tamanho,
        externos,
    )


def divergencias_def(
    dataset_id: str, contrato: Any, campos: Iterable[DefCampo]
) -> list[str]:
    """Divergências entre as chaves ``dominio`` do contrato e os ``.def``.

    Só olha colunas que já têm ``dominio`` ou ``dominios_por_epoca`` (o mapa é curado à
    mão e entra aos poucos). Tabela própria (``quantilica_*``) não está em ``.def`` e
    não é conferida aqui.

    - ``def_nao_aponta``: o ``.def`` traz o campo, mas nenhuma de suas tabelas é a do
      ``dominio`` da coluna (nem as de ``dominios_agrupamento`` ou das épocas);
    - ``fora_do_def``: o contrato aponta tabela de domínio para um campo que o ``.def``
      não traz.

    Uma coluna do ``.def`` com tabela e sem ``dominio`` no contrato só é listada
    (``sem_dominio``) em dataset que já tem ao menos uma coluna mapeada.
    """
    campos_def = campos_do_dataset(dataset_id, contrato, campos)
    mapeadas = [
        c
        for c in contrato.fields
        if getattr(c, "dominio", None) or getattr(c, "dominios_por_epoca", ())
    ]
    saida: list[str] = []
    for coluna in contrato.fields:
        dominio = getattr(coluna, "dominio", None)
        epocas = getattr(coluna, "dominios_por_epoca", ()) or ()
        linhas = [
            linha
            for fonte in _fontes_da_coluna(coluna)
            for linha in campos_def.get(fonte, [])
        ]
        if dominio or epocas:
            alvos = [dominio] if dominio else [e.dominio for e in epocas]
            alvo = {
                a.partition("/")[2]
                for a in (*alvos, *getattr(coluna, "dominios_agrupamento", ()))
            }
            if all(a.startswith(PREFIXO_PROPRIA) for a in alvo):
                continue
            if not linhas:
                saida.append(f"{dataset_id}|{coluna.name}|fora_do_def")
            elif not alvo & {c.arquivo.rsplit(".", 1)[0] for c in linhas}:
                saida.append(f"{dataset_id}|{coluna.name}|def_nao_aponta")
        elif mapeadas and linhas:
            saida.append(f"{dataset_id}|{coluna.name}|sem_dominio")
    return sorted(saida)
