"""Procura rótulo errado nas ligações coluna → domínio dos contratos.

Cobertura de código não prova acerto: a mesma coluna pode ter outra tabela na época
dos dados (``.def`` de pacote encerrado), outra tabela para o mesmo campo (linha do
``.def`` qualificada pelo agravo) ou a mesma tabela com outro rótulo noutra vigência.
Para cada ligação (``dominio`` e ``dominios_agrupamento``), este script monta todas as
tabelas candidatas dos pacotes, aplica os rótulos aos valores que o dataset de fato tem
e compara com o rótulo que o ``quantilica lake rotular`` dá por padrão. Os pacotes, o
lake de domínios e as contagens só são lidos.

Sem ``.def`` que documente a mudança, o sinal é o próprio dado, e por isso cada ligação
também é vista ano a ano: a cobertura que despenca em parte dos anos (outra numeração)
e, nas tabelas pequenas, o código comum que some ou o que passa a dominar (outra
codificação). Esses sinais saem em ``conflitos.tsv`` com a candidata ``anos/cobertura``
ou ``anos/codigos``.

Há ainda a tabela que já nasce errada, que nenhuma comparação entre tabelas acusa: o
código frequente que ela rotula como "Ign/Branco", "Ignorado" ou "não se aplica" e que é
outra coisa. Sai em ``rotulos_genericos.tsv`` todo código assim que pesa na coluna, a
menos que o dicionário oficial (``categorias_sinan.tsv``, de
``extrair_categorias_sinan.py``) lhe dê um rótulo da mesma natureza.

E há o recorte (``dominio_posicao``/``dominio_tamanho``) que come parte do código: em
``recortes.tsv`` sai toda ligação em que o recorte descarta conteúdo do valor bruto, ou
é menor que o código da tabela, com os valores brutos ao lado do rótulo, e a fração das
linhas em que um código diferente de zero vira zeros (``06`` lido como ``0``).

Uso (com o extra ``analysis``)::

    python scripts/conferir_dominios.py <pasta _auxiliar> <lake dos dominio-*>
        <contagens> --dados <lake dos dados>
        [--saida tests/fixtures/dominios] [--detalhe conflitos.tsv]

``<contagens>`` tem um ``<dataset>.parquet`` por dataset com ``coluna``, ``ano``,
``valor`` e ``n``. Saem ``ligacoes_conferidas.tsv`` (cada ligação examinada),
``rotulos_genericos.tsv``, ``recortes.tsv`` e ``conflitos.tsv`` (uma linha por tabela
candidata que daria outro rótulo a valores presentes); ``--detalhe`` grava os conflitos
com exemplos, para quem for julgar. Os testes exigem que toda ligação dos contratos
esteja entre as examinadas e que todo conflito dela tenha linha em
``scripts/mapa_dominios/conflitos_aceitos.tsv``, todo rótulo genérico frequente, em
``genericos_aceitos.tsv``, e todo recorte, em ``recortes_aceitos.tsv``, com o motivo.
Ligação nova ou trocada pede rodar de novo. ``<pasta _auxiliar>`` precisa ter os pacotes
de todos os sistemas: sem eles não há tabela candidata, e o script para.

Ligação por época (``dominios_por_epoca``) é conferida período a período: só os
valores dos anos do período, contra a tabela na vigência do fim dele e as candidatas
de pacotes que se sobrepõem a ele. ``ligacoes_conferidas.tsv`` traz a cobertura dos
anos das duas bordas e ``buracos.tsv``, os registros preenchidos de anos sem período
(ficam sem rótulo). As contagens são anuais: corte por mês se confere no lake.

Onde outra variável do próprio registro confirma o rótulo (:data:`CRUZAMENTOS`: a APAC
e o número da APAC, o motivo de cobrança e o óbito), o cruzamento é feito mês a mês no
lake dos dados (``--dados``, a pasta com um diretório por dataset) e sai em
``cruzamentos.tsv``. O teste recusa, sem aceite possível, o período que alcance um mês
em que o cruzamento falha.
"""

from __future__ import annotations

import argparse
import re
import sys
import unicodedata
import zipfile
from collections import defaultdict
from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass
from datetime import date, timedelta
from difflib import SequenceMatcher
from functools import cache
from pathlib import Path
from statistics import median

import polars as pl

from datasus_fetcher import lake_dominios as ld
from datasus_fetcher.lake_contratos import contrato
from datasus_fetcher.meta import datasets as META_DATASETS

#: Palavras que invertem ou restringem o sentido: se só um dos rótulos as tem, difere.
_MARCAS = frozenset(
    ("nao", "sem", "com", "outro", "outra", "outros", "outras")
    + ("ignorado", "inexistente", "invalido", "pos", "pre")
)
_SEMELHANCA_MINIMA = 0.85
_VAZIAS = frozenset("de da do das dos e a o em na no".split())
#: Candidata que junta ao menos dois códigos por rótulo, numa lista grande, é
#: agrupamento (capítulo da CID, região, grupo de procedimentos), não outra leitura.
_CODIGOS_DE_AGRUPAMENTO = 40
_RAZAO_DE_AGRUPAMENTO = 0.5
#: Sinais por ano: linhas mínimas num ano e, na cobertura, o melhor e o pior.
_LINHAS_DA_COBERTURA = 100
_COBERTURA_BOA, _COBERTURA_RUIM = 0.9, 0.7
#: Distribuição: só tabelas pequenas, anos cheios e ao menos quatro deles.
_CODIGOS_DA_DISTRIBUICAO = 25
_LINHAS_DA_DISTRIBUICAO = 1000
_ANOS_DA_DISTRIBUICAO = 4
#: Rótulo que só diz que não se sabe: oscila com o preenchimento, não com o código.
_RE_SEM_INFORMACAO = re.compile(
    r"^(\d+ *- *)?(ign|em branco|branco|sem inf|n[aã]o (inf|preench|classif))", re.I
)
#: Peso a partir do qual um código com rótulo genérico pede explicação.
_FRACAO_DE_GENERICO, _LINHAS_DE_GENERICO = 0.005, 100_000
#: O rótulo genérico começa por uma destas expressões (depois do próprio código) ou,
#: curto, traz "ignorado" ou "/branco". Nome de doença, hospital ou município não é.
_RE_GENERICO = re.compile(
    r"^(\W*[0-9A-Z]{0,3}\d[\d.]*\s+)?(cid |idade |munic[ií]pio )?"
    r"(ign|em branco|branco$|sem inf|inv[aá]l|indevid|inexist|desconhecid[oa]$"
    r"|n[aã]o (se aplica|informad|preenchid|classificad))",
    re.I,
)
_RE_GENERICO_CURTO = re.compile(
    r"\bign(orad[oa]s?)?\b|/ ?branco\b|n[aã]o (inf|se aplica)", re.I
)
_PALAVRAS_DE_ROTULO_CURTO = 6


@dataclass(frozen=True)
class Ligacao:
    """Uma tabela que rotula uma coluna de um dataset."""

    dataset: str
    coluna: str
    dominio: str
    posicao: int | None
    tamanho: int | None
    desde: str | None = None
    ate: str | None = None

    @property
    def por_epoca(self) -> bool:
        return self.desde is not None or self.ate is not None

    @property
    def anos(self) -> tuple[int, int]:
        """Primeiro e último ano do período (0 e 9999 nas pontas abertas)."""
        return (
            int(self.desde[:4]) if self.desde else 0,
            int(self.ate[:4]) if self.ate else 9999,
        )

    @property
    def referencia(self) -> date | None:
        """A data da vigência que o ``rotular`` usa no período; ``None``: a corrente."""
        if self.ate is None:
            return None
        ano, _, mes = self.ate.partition("-")
        if not mes or mes == "12":
            return date(int(ano), 12, 31)
        return date(int(ano), int(mes) + 1, 1) - timedelta(days=1)


def ligacoes(dataset_id: str) -> list[tuple[Ligacao, tuple[str, ...]]]:
    """``(ligação, campos da fonte)``: principal, agrupamentos e uma por época."""
    try:
        campos = contrato(dataset_id).fields
    except FileNotFoundError:
        return []
    saida = []
    for c in campos:
        alvos = [
            (d, None, None) for d in (c.dominio, *(c.dominios_agrupamento or ())) if d
        ]
        alvos += [(e.dominio, e.desde, e.ate) for e in c.dominios_por_epoca]
        fontes = tuple(str(f).upper() for f in c.nome_na_fonte or ())
        for dominio, desde, ate in alvos:
            ligacao = Ligacao(
                dataset_id,
                c.name,
                dominio,
                c.dominio_posicao,
                c.dominio_tamanho,
                desde,
                ate,
            )
            saida.append((ligacao, fontes))
    return saida


def normalizar(rotulo: str, codigo: str) -> list[str]:
    """Palavras do rótulo sem acento, caixa, pontuação nem o código repetido."""
    texto = unicodedata.normalize("NFKD", rotulo.lower())
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    palavras = re.findall(r"[a-z]+|\d+", texto)
    proprio = re.findall(r"[a-z]+|\d+", codigo.lower())
    if proprio and palavras[: len(proprio)] == proprio:
        palavras = palavras[len(proprio) :]
    return [p for p in palavras if p not in _VAZIAS]


@cache
def mesmo_rotulo(a: str, b: str, codigo: str) -> bool:
    """Se os dois rótulos só mudam a grafia."""
    pa, pb = normalizar(a, codigo), normalizar(b, codigo)
    if pa == pb or "".join(pa) == "".join(pb):
        return True
    numeros = [sorted(int(p) for p in x if p.isdigit()) for x in (pa, pb)]
    if numeros[0] != numeros[1]:
        return False
    if (set(pa) ^ set(pb)) & _MARCAS:
        return False
    return SequenceMatcher(None, "".join(pa), "".join(pb)).ratio() >= _SEMELHANCA_MINIMA


@dataclass(frozen=True)
class Tabela:
    """Rótulos de uma tabela de um pacote."""

    rotulos: dict[str, str]
    largura: int


def _largura(rotulos: dict[str, str]) -> int:
    return max((len(c) for c in rotulos), default=0)


def rotulos_de(t: ld.TabelaDominio) -> Tabela:
    """Um rótulo por código: o do maior nível, na menor sequência (como ``rotular``)."""
    melhor: dict[str, tuple[int, int, str]] = {}
    for codigo, rotulo, sequencia, nivel, _ in t.linhas:
        if codigo is None or not rotulo:
            continue
        chave = codigo.strip()
        atual = melhor.get(chave)
        if atual is None or (-nivel, sequencia) < (-atual[0], atual[1]):
            melhor[chave] = (nivel, sequencia, rotulo)
    rotulos = {c: r for c, (_, _, r) in melhor.items()}
    return Tabela(rotulos, t.largura or _largura(rotulos))


@dataclass(frozen=True)
class Candidata:
    """Uma tabela que outro ``.def``, época ou agravo dá ao mesmo campo."""

    pacote: str
    arquivo_def: str
    tabela: str
    posicao: int | None
    linha: str
    inicio: int
    fim: int

    @property
    def chave(self) -> str:
        return f"{self.pacote}/{self.tabela}" + (
            f"@{self.posicao}" if self.posicao not in (None, 1) else ""
        )


class Pacotes:
    """``.def`` e tabelas de todos os pacotes de um sistema."""

    def __init__(self, raiz: Path, sistema: str) -> None:
        self.tabelas: dict[tuple[str, str], Tabela] = {}
        self.campos: dict[str, list[Candidata]] = defaultdict(list)
        nomes: dict[str, set[str]] = defaultdict(set)
        pasta = raiz / sistema
        for z in sorted(pasta.glob("*.zip")):
            pacote = ld.pacote_de(z)
            if pacote is None:
                continue
            inicio = pacote.inicio.year if pacote.inicio and pacote.fim else 0
            fim = pacote.fim.year if pacote.fim else 9999
            for t in ld.ler_pacote(z)[0]:
                self.tabelas[pacote.arquivo, t.tabela] = rotulos_de(t)
                nomes[t.tabela].add(pacote.arquivo)
            with zipfile.ZipFile(z) as zf:
                for info in zf.infolist():
                    if not info.filename.lower().endswith(".def"):
                        continue
                    nome = Path(info.filename).name
                    for c in ld.ler_def(zf.read(info), nome):
                        tabela = c.arquivo.rsplit(".", 1)[0]
                        self.campos[c.campo].append(
                            Candidata(
                                pacote.arquivo,
                                nome,
                                tabela,
                                c.posicao,
                                c.rotulo,
                                inicio,
                                fim,
                            )
                        )
        self.nomes = nomes
        self.periodos = {
            p.arquivo: (
                p.inicio.year if p.inicio and p.fim else 0,
                p.fim.year if p.fim else 9999,
            )
            for p in ld.pacotes().values()
            if p.sistema == sistema
        }

    def _def_de_origem(self, dataset: str, campo: str) -> str:
        """O ``.def`` de pacote vigente que decodifica o campo no dataset."""
        lista = ld.defs_do_mapa().get(dataset, ())
        por_chave = {
            f"{c.pacote}/{c.arquivo_def}".lower()
            for c in self.campos.get(campo, [])
            if c.fim == 9999
        }
        for chave in lista:
            if chave.lower() in por_chave:
                return chave.lower()
            if any(
                f"{c.pacote}/{c.arquivo_def}".lower() == chave.lower()
                for c in self.campos.get(campo, [])
            ):
                break  # o primeiro da lista com o campo é de pacote encerrado
        return ""

    def candidatas(
        self, dataset: str, campos: tuple[str, ...], tabela: str, posicao: int | None
    ) -> list[Candidata]:
        """As tabelas dos ``.def`` para os campos e a própria tabela noutras épocas.

        De pacote vigente só valem as linhas do mesmo ``.def`` que decodifica o campo
        no dataset (os demais são de outro tipo de arquivo ou de outro agravo); de
        pacote encerrado valem todas, porque descrevem os anos antigos do dado.
        """
        saida: dict[str, Candidata] = {}
        for campo in campos:
            origem = self._def_de_origem(dataset, campo)
            for c in self.campos.get(campo, []):
                if origem and c.fim == 9999:
                    if f"{c.pacote}/{c.arquivo_def}".lower() != origem:
                        continue
                if (c.pacote, c.tabela) in self.tabelas:
                    saida.setdefault(c.chave, c)
        for pacote in sorted(self.nomes.get(tabela, ())):
            inicio, fim = self.periodos[pacote]
            c = Candidata(pacote, "", tabela, posicao, "", inicio, fim)
            saida.setdefault(c.chave, c)
        return [saida[k] for k in sorted(saida)]


class Dominios:
    """Rótulos que o ``rotular`` dá por padrão (vigência corrente do lake)."""

    def __init__(self, lake: Path) -> None:
        self._pasta = lake / "datasus"
        self._datasets: dict[str, pl.DataFrame] = {}

    def tabela(self, dominio: str, referencia: date | None = None) -> Tabela:
        dataset, _, tabela = dominio.partition("/")
        if dataset not in self._datasets:
            arquivos = sorted((self._pasta / dataset).rglob("*.parquet"))
            self._datasets[dataset] = pl.concat(pl.read_parquet(a) for a in arquivos)
        linhas = self._datasets[dataset].filter(
            (pl.col("tabela") == tabela) & pl.col("codigo").is_not_null()
        )
        todas = linhas.select(pl.col("codigo").str.strip_chars().str.len_chars())
        fim = pl.col("data_fim_vigencia")
        if referencia is None:
            correntes = linhas.filter(fim.is_null())
        else:
            ini = pl.col("data_inicio_vigencia")
            correntes = linhas.filter(
                (ini.is_null() | (ini <= referencia))
                & (fim.is_null() | (fim >= referencia))
            )
        if correntes.is_empty() and referencia is None:
            correntes = linhas.filter(fim == fim.max())
        correntes = correntes.sort(
            "nivel",
            "data_inicio_vigencia",
            "sequencia",
            descending=[True, True, False],
            nulls_last=True,
        )
        rotulos: dict[str, str] = {}
        for codigo, rotulo in correntes.select("codigo", "rotulo").iter_rows():
            if rotulo:
                rotulos.setdefault(codigo.strip(), rotulo)
        return Tabela(rotulos, int(todas.to_series().max() or 0))


def recorte(valor: str, posicao: int | None, tamanho: int | None, largura: int) -> str:
    """O código dentro do valor, como o ``rotular`` recorta."""
    if posicao is None and tamanho is None:
        return valor.strip()
    inicio = (posicao or 1) - 1
    return valor[inicio : inicio + (tamanho or largura)].strip()


def recorte_da_candidata(
    valor: str, ligacao: Ligacao, c: Candidata, outra: Tabela
) -> str:
    """O código que a candidata leria: o recorte do ``.def`` dela (``.dbf``: tudo).

    A mesma tabela noutra época (sem ``.def``) usa o recorte da própria ligação.
    """
    if not c.arquivo_def:
        return recorte(valor, ligacao.posicao, ligacao.tamanho, outra.largura)
    return recorte(valor, c.posicao, outra.largura if c.posicao else None, 0)


def contagens(arquivo: Path, coluna: str) -> list[tuple[str, int, int]]:
    """``(valor, ano, n)`` de uma coluna; ano 0 quando o dataset não o tem."""
    quadro = (
        pl.scan_parquet(arquivo)
        .filter((pl.col("coluna") == coluna) & pl.col("valor").is_not_null())
        .group_by("valor", "ano")
        .agg(pl.col("n").sum())
        .collect(engine="streaming")
    )
    return [
        (v, int(a) if a and a.isdigit() else 0, n)
        for v, a, n in quadro.select("valor", "ano", "n").iter_rows()
    ]


def agrupar_por_valor(
    valores: list[tuple[str, int, int]], inicio: int, fim: int
) -> dict[str, tuple[int, int, int]]:
    """``valor → (n, primeiro ano, último ano)`` nos anos da janela (0 = sem ano)."""
    saida: dict[str, tuple[int, int, int]] = {}
    for valor, ano, n in valores:
        if ano and not inicio <= ano <= fim:
            continue
        atual = saida.get(valor)
        if atual is None:
            saida[valor] = (n, ano, ano)
        else:
            saida[valor] = (atual[0] + n, min(atual[1], ano), max(atual[2], ano))
    return saida


def conflitos_da_ligacao(
    ligacao: Ligacao,
    usada: Tabela,
    candidatas: list[tuple[Candidata, Tabela]],
    valores: list[tuple[str, int, int]],
) -> list[dict[str, object]]:
    """Uma linha por candidata que daria outro rótulo a valores presentes no dado."""
    saida = []
    janelas: dict[tuple[int, int], list[tuple[str, str, str, int, int, int]]] = {}
    for c, outra in candidatas:
        janela = (c.inicio, c.fim)
        if janela not in janelas:
            linhas = []
            for valor, (n, a0, a1) in agrupar_por_valor(valores, *janela).items():
                codigo = recorte(valor, ligacao.posicao, ligacao.tamanho, usada.largura)
                aqui = usada.rotulos.get(codigo)
                if aqui is not None:
                    linhas.append((valor, codigo, aqui, n, a0, a1))
            janelas[janela] = linhas
        divergentes: dict[tuple[str, str, str], int] = defaultdict(int)
        anos: set[int] = set()
        comparados = 0
        nossos: dict[str, tuple[str, str]] = {}
        origem: dict[str, tuple[int, str]] = {}
        for valor, codigo, aqui, n, a0, a1 in janelas[janela]:
            la = outra.rotulos.get(recorte_da_candidata(valor, ligacao, c, outra))
            if la is None:
                continue
            comparados += n
            nossos[codigo] = (aqui, la)
            if not mesmo_rotulo(aqui, la, codigo):
                divergentes[codigo, aqui, la] += n
                if valor.strip() != codigo:
                    origem[codigo] = max(origem.get(codigo, (0, "")), (n, valor))
                anos.update(a for a in (a0, a1) if a)
        if not divergentes or (
            c.tabela != ligacao.dominio.partition("/")[2].removeprefix("online_")
            and len(nossos) >= _CODIGOS_DE_AGRUPAMENTO
            and len({b for _, b in nossos.values()})
            <= _RAZAO_DE_AGRUPAMENTO * len(nossos)
        ):
            continue
        maiores = sorted(divergentes.items(), key=lambda x: (-x[1], x[0]))
        saida.append(
            {
                "dataset": ligacao.dataset,
                "coluna": ligacao.coluna,
                "dominio": ligacao.dominio,
                "candidata": c.chave,
                "registros": sum(divergentes.values()),
                "comparados": comparados,
                "codigos": len(divergentes),
                "codigos_comparados": len(nossos),
                "anos": f"{min(anos)}-{max(anos)}" if anos else "",
                "linha_def": f"{c.arquivo_def}: {c.linha}" if c.arquivo_def else "",
                "exemplos": " ; ".join(
                    (f"{origem[cod][1].strip()}>" if cod in origem else "")
                    + f"{cod}={a} | {b} ({n})"
                    for (cod, a, b), n in maiores[:8]
                ),
            }
        )
    return saida


def classe_generica(rotulo: str) -> str:
    """A natureza do rótulo que não diz o que o código é; vazia nos demais."""
    curto = len(re.findall(r"\w+", rotulo)) <= _PALAVRAS_DE_ROTULO_CURTO
    if not _RE_GENERICO.search(rotulo) and not (
        curto and _RE_GENERICO_CURTO.search(rotulo)
    ):
        return ""
    if re.search(r"n[aã]o se aplica", rotulo, re.I) and "ign" not in rotulo.lower():
        return "nao_se_aplica"
    if re.search(r"inv[aá]l|indevid|inexist", rotulo, re.I):
        return "invalido"
    return "ignorado"


def categorias(arquivo: Path) -> dict[tuple[str, str], dict[str, str]]:
    """``(dataset, coluna) → {código sem zeros à esquerda: categoria}``."""
    saida: dict[tuple[str, str], dict[str, str]] = defaultdict(dict)
    if arquivo.is_file():
        for linha in arquivo.read_text("utf-8").split("\n")[1:]:
            if linha:
                dataset, coluna, codigo, rotulo = linha.split("\t")[:4]
                saida[dataset, coluna][codigo] = rotulo
    return saida


def genericos_da_ligacao(
    ligacao: Ligacao,
    usada: Tabela,
    valores: list[tuple[str, int, int]],
    oficiais: dict[str, str],
) -> list[dict[str, object]]:
    """Códigos frequentes que saem com rótulo genérico sem o dicionário confirmar.

    Ficam de fora o vazio, o valor só de noves (a convenção de ignorado) e o valor só
    de zeros quando o dicionário da coluna tem categorias e o zero não é uma delas.
    """
    total = 0
    por_codigo: dict[str, int] = defaultdict(int)
    brutos: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    for valor, _, n in valores:
        texto = valor.strip()
        if not texto:
            continue
        total += n
        zeros_sem_categoria = set(texto) == {"0"} and oficiais and "0" not in oficiais
        if set(texto) != {"9"} and not zeros_sem_categoria:
            codigo = recorte(valor, ligacao.posicao, ligacao.tamanho, usada.largura)
            por_codigo[codigo] += n
            brutos[codigo][texto] += n

    def bruto(codigo: str) -> str:
        """Com recorte, o valor de onde o código mais saiu."""
        if ligacao.posicao is None and ligacao.tamanho is None:
            return ""
        vistos = brutos.get(codigo)
        return max(vistos, key=lambda v: (vistos[v], v)) if vistos else ""

    def pesa(n: int) -> bool:
        return n / total >= _FRACAO_DE_GENERICO or n >= _LINHAS_DE_GENERICO

    por_rotulo: dict[str, list[tuple[str, int, str]]] = defaultdict(list)
    for codigo, n in sorted(por_codigo.items()):
        rotulo = usada.rotulos.get(codigo, "")
        classe = classe_generica(rotulo)
        if not classe:
            continue
        chave = (codigo.lstrip("0") or "0") if codigo.isdigit() else codigo
        oficial = oficiais.get(chave, "")
        if classe_generica(oficial) != classe:
            por_rotulo[rotulo].append((codigo, n, oficial))
    saida = []
    for rotulo, codigos in sorted(por_rotulo.items()):
        achados = [x for x in codigos if pesa(x[1])]
        # nenhum código pesa sozinho, mas o rótulo junta muitos (faixa de idade)
        if not achados and pesa(soma := sum(n for _, n, _ in codigos)):
            achados = [("varios", soma, "")]
        saida += [
            {
                "dataset": ligacao.dataset,
                "coluna": ligacao.coluna,
                "dominio": ligacao.dominio,
                "codigo": codigo,
                "bruto": bruto(codigo),
                "registros": n,
                "fracao": f"{n / total:.4f}",
                "rotulo": rotulo,
                "dicionario": oficial,
            }
            for codigo, n, oficial in achados
        ]
    return saida


def recorte_da_ligacao(
    ligacao: Ligacao, usada: Tabela, valores: list[tuple[str, int, int]]
) -> dict[str, object] | None:
    """O que o recorte descarta; ``None`` sem recorte ou quando nada se perde."""
    if ligacao.posicao is None and ligacao.tamanho is None:
        return None
    total = cortadas = zeradas = 0
    brutos: dict[str, int] = defaultdict(int)
    for valor, _, n in valores:
        texto = valor.strip()
        if not texto:
            continue
        total += n
        codigo = recorte(valor, ligacao.posicao, ligacao.tamanho, usada.largura)
        brutos[texto] += n
        if codigo != texto:
            cortadas += n
        if codigo and set(codigo) == {"0"} and set(texto) != {"0"}:
            zeradas += n
    estreito = (ligacao.tamanho or usada.largura) < usada.largura
    if not cortadas and not estreito:
        return None
    exemplos = []
    for bruto, n in sorted(brutos.items(), key=lambda x: (-x[1], x[0]))[:5]:
        codigo = recorte(bruto, ligacao.posicao, ligacao.tamanho, usada.largura)
        rotulo = usada.rotulos.get(codigo, "(sem rótulo)")
        exemplos.append(f"{bruto}>{codigo}={rotulo[:40]} ({n / total:.0%})")
    return {
        "dataset": ligacao.dataset,
        "coluna": ligacao.coluna,
        "dominio": ligacao.dominio,
        "recorte": f"{ligacao.posicao or 1}:{ligacao.tamanho or usada.largura}",
        "largura": usada.largura,
        "cortado": f"{cortadas / total:.4f}" if total else "0.0000",
        "zerado": f"{zeradas / total:.4f}" if total else "0.0000",
        "exemplos": " ; ".join(exemplos),
    }


def do_periodo(
    ligacao: Ligacao, valores: list[tuple[str, int, int]]
) -> list[tuple[str, int, int]]:
    """Os valores dos anos do período da ligação (todos, sem época)."""
    inicio, fim = ligacao.anos
    return [v for v in valores if not ligacao.por_epoca or inicio <= v[1] <= fim]


def bordas(ligacao: Ligacao, usada: Tabela, valores: list[tuple[str, int, int]]) -> str:
    """``ano:cobertura`` do primeiro e do último ano com dado no período."""
    if not ligacao.por_epoca:
        return ""
    por_ano: dict[int, list[int]] = defaultdict(lambda: [0, 0])
    for valor, ano, n in valores:
        if valor.strip():
            codigo = recorte(valor, ligacao.posicao, ligacao.tamanho, usada.largura)
            por_ano[ano][0] += n
            por_ano[ano][1] += n if codigo in usada.rotulos else 0
    anos = sorted(por_ano)
    return " ".join(
        f"{a}:{por_ano[a][1] / por_ano[a][0]:.3f}"
        for a in dict.fromkeys(anos[:1] + anos[-1:])
    )


def buraco(
    periodos: list[Ligacao], valores: list[tuple[str, int, int]]
) -> dict[str, object] | None:
    """Registros preenchidos de anos que nenhum período da coluna cobre."""
    fora: dict[int, int] = defaultdict(int)
    for valor, ano, n in valores:
        if valor.strip() and not any(x.anos[0] <= ano <= x.anos[1] for x in periodos):
            fora[ano] += n
    if not fora:
        return None
    return {
        "dataset": periodos[0].dataset,
        "coluna": periodos[0].coluna,
        "anos": _trechos(sorted(fora)),
        "registros": sum(fora.values()),
    }


def _sobrepoe(ligacao: Ligacao, sistema: str, pacote: str) -> bool:
    """Se a vigência do pacote toca o período da ligação."""
    p = ld.pacotes()[sistema, pacote]
    inicio, fim = ligacao.anos
    return (p.inicio.year if p.inicio else 0) <= fim and (
        p.fim.year if p.fim else 9999
    ) >= inicio


def _trechos(anos: list[int]) -> str:
    """Anos em ordem como trechos contínuos: ``1994, 1996-1998``."""
    trechos: list[list[int]] = []
    for ano in anos:
        if trechos and ano == trechos[-1][1] + 1:
            trechos[-1][1] = ano
        else:
            trechos.append([ano, ano])
    return ", ".join(str(a) if a == b else f"{a}-{b}" for a, b in trechos)


def _faixa(anos: list[int]) -> str:
    return f"{anos[0]}-{anos[-1]}"


def sinais_por_ano(
    ligacao: Ligacao, usada: Tabela, valores: list[tuple[str, int, int]]
) -> list[dict[str, object]]:
    """Anos em que o dado não parece usar os códigos da tabela como nos demais."""
    por_ano: dict[int, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    for valor, ano, n in valores:
        if ano and valor.strip():
            codigo = recorte(valor, ligacao.posicao, ligacao.tamanho, usada.largura)
            por_ano[ano][codigo] += n
    if not usada.rotulos or not por_ano:
        return []
    totais = {a: sum(d.values()) for a, d in por_ano.items()}

    def linha(sinal: str, anos: list[int], codigos: int, detalhe: str) -> dict:
        return {
            "dataset": ligacao.dataset,
            "coluna": ligacao.coluna,
            "dominio": ligacao.dominio,
            "candidata": f"anos/{sinal}",
            "registros": sum(totais[a] for a in anos),
            "comparados": sum(totais.values()),
            "codigos": codigos,
            "codigos_comparados": len(usada.rotulos),
            "anos": _faixa(anos),
            "linha_def": "",
            "exemplos": detalhe,
        }

    saida = []
    cobertura = {
        a: sum(n for c, n in d.items() if c in usada.rotulos) / totais[a]
        for a, d in por_ano.items()
        if totais[a] >= _LINHAS_DA_COBERTURA
    }
    if cobertura and max(cobertura.values()) >= _COBERTURA_BOA:
        ruins = sorted(a for a, x in cobertura.items() if x < _COBERTURA_RUIM)
        if ruins:
            pior = min(cobertura[a] for a in ruins)
            saida.append(
                linha("cobertura", ruins, 0, f"cobertura mínima {pior:.0%} por ano")
            )

    cheios = sorted(a for a in por_ano if totais[a] >= _LINHAS_DA_DISTRIBUICAO)
    if (
        len(usada.rotulos) > _CODIGOS_DA_DISTRIBUICAO
        or len(cheios) < _ANOS_DA_DISTRIBUICAO
    ):
        return saida
    fracao = {a: {c: n / totais[a] for c, n in por_ano[a].items()} for a in cheios}
    codigos = {
        c
        for a in cheios
        for c in fracao[a]
        if c in usada.rotulos and not _RE_SEM_INFORMACAO.match(usada.rotulos[c])
    }
    mediana = {c: median(fracao[a].get(c, 0) for a in cheios) for c in codigos}
    ruins, envolvidos = [], {}
    for a in cheios:
        mudou = [
            c
            for c in sorted(codigos)
            if (mediana[c] >= 0.08 and fracao[a].get(c, 0) < 0.005)
            or (
                fracao[a].get(c, 0) >= 0.15
                and fracao[a].get(c, 0) >= 2.2 * mediana[c] + 0.05
            )
        ]
        if mudou:
            ruins.append(a)
            for c in mudou:
                envolvidos.setdefault(c, a)
    if ruins:
        detalhe = " ; ".join(
            f"{c}={usada.rotulos[c]} {fracao[a].get(c, 0):.0%} em {a}, "
            f"mediana {mediana[c]:.0%}"
            for c, a in sorted(envolvidos.items())[:8]
        )
        saida.append(linha("codigos", ruins, len(envolvidos), detalhe))
    return saida


#: Salto: a participação do código entre os valores informativos muda ao menos
#: ``_SALTO_PONTOS`` e ``_SALTO_RAZAO`` vezes de um ano para o seguinte, ou o código
#: praticamente some ou surge (de ``_SALTO_SUMICO`` para um décimo disso).
_SALTO_PONTOS, _SALTO_RAZAO, _SALTO_SUMICO = 0.02, 3.0, 0.005
#: Mudança deste tamanho salta qualquer que seja a razão.
_SALTO_GRANDE = 0.2
#: Surto: numa UF e num ano o código passa de ``_SALTO_SUMICO`` e vale ao menos
#: ``_SURTO_RAZAO`` vezes o que vale no resto do país no mesmo ano e no ano em que a
#: própria UF menos o usa. Pega o uso local que não chega a ``_SALTO_PONTOS``.
_SURTO_RAZAO = 5.0
#: Linhas informativas do ano, no país e na UF, para a participação valer; e linhas
#: do código no lado maior.
_LINHAS_DO_ANO, _LINHAS_DO_ANO_NA_UF, _LINHAS_DO_SALTO = 1_000, 500, 100
#: Identificadores de cadastro: o código abre, fecha e muda de dono do registro, mas
#: não de sentido. O salto deles sai sem lugar e ano (``*``) e é aceito em bloco.
CADASTRO = frozenset({"codigo_estabelecimento", "codigo_municipio_gestao"})


def anos_inteiros(ligacao: Ligacao) -> tuple[int, int]:
    """Anos que o período cobre de janeiro a dezembro: o ano cortado mistura duas
    tabelas e pareceria salto."""
    inicio, fim = ligacao.anos
    if ligacao.desde and ligacao.desde[5:] not in ("", "01"):
        inicio += 1
    if ligacao.ate and ligacao.ate[5:] not in ("", "12"):
        fim -= 1
    return inicio, fim


def saltos(
    ligacao: Ligacao,
    usada: Tabela,
    linhas: pl.DataFrame,
    periodos: Sequence[Ligacao] = (),
) -> list[dict[str, object]]:
    """Códigos rotulados cuja participação salta de um ano para o outro.

    ``linhas`` traz ``uf`` (do arquivo; ``br`` ou vazio nos nacionais), ``ano``,
    ``valor`` e ``n``. O país é a soma das UFs (sem a cópia nacional, quando há as
    duas). "Ignorado", branco e zeros sem nome não entram na conta: a mudança de
    preenchimento não é troca de sentido. ``par`` é o código que, no mesmo lugar e
    ano, fez o movimento contrário de tamanho comparável (até o dobro).

    ``periodos`` são os da mesma coluna que usam a mesma tabela (sem eles, o de
    ``ligacao``): os anos de todos entram numa série só e cada ano se compara com o
    anterior ligado, mesmo com anos sem rótulo no meio.
    """
    ligados: set[int] = set()
    for periodo in periodos or (ligacao,):
        inicio, fim = anos_inteiros(periodo)
        ligados.update(range(inicio, min(fim, 2100) + 1))
    nas_ufs = linhas.filter(~pl.col("uf").is_in(["br", ""]))
    base = nas_ufs if nas_ufs.height else linhas
    contagem: dict[str, dict[int, dict[str, int]]] = defaultdict(
        lambda: defaultdict(lambda: defaultdict(int))
    )
    rotulo_de: dict[str, str | None] = {}
    for uf, ano, valor, n in base.select("uf", "ano", "valor", "n").iter_rows():
        if valor is None or not valor.strip() or ano not in ligados:
            continue
        codigo = recorte(valor, ligacao.posicao, ligacao.tamanho, usada.largura)
        rotulo = usada.rotulos.get(codigo)
        if rotulo is None and not codigo.strip("0"):
            continue
        if rotulo is not None and _RE_SEM_INFORMACAO.match(rotulo):
            continue
        rotulo_de[codigo] = rotulo
        for lugar in ("*", uf) if uf not in ("br", "") else ("*",):
            contagem[lugar][ano][codigo] += n
    saida = []
    for lugar, por_ano in contagem.items():
        minimo = _LINHAS_DO_ANO if lugar == "*" else _LINHAS_DO_ANO_NA_UF
        totais = {a: sum(d.values()) for a, d in por_ano.items()}
        anos = sorted(a for a, total in totais.items() if total >= minimo)
        for antes, ano in zip(anos, anos[1:], strict=False):
            mudou = {}
            for codigo in por_ano[antes].keys() | por_ano[ano].keys():
                n0, n1 = por_ano[antes].get(codigo, 0), por_ano[ano].get(codigo, 0)
                p0, p1 = n0 / totais[antes], n1 / totais[ano]
                alto, baixo = max(p0, p1), min(p0, p1)
                if max(n0, n1) < _LINHAS_DO_SALTO:
                    continue
                if (
                    (alto - baixo >= _SALTO_PONTOS and alto >= _SALTO_RAZAO * baixo)
                    or alto - baixo >= _SALTO_GRANDE
                    or (alto >= _SALTO_SUMICO and alto >= 10 * baixo)
                ):
                    mudou[codigo] = (p0, p1)
            for codigo, (p0, p1) in mudou.items():
                if rotulo_de[codigo] is None:
                    continue
                pares = [
                    (abs((q1 - q0) + (p1 - p0)), outro)
                    for outro, (q0, q1) in mudou.items()
                    if (q1 - q0) * (p1 - p0) < 0
                    and 0.5 <= abs(q1 - q0) / abs(p1 - p0) <= 2
                ]
                saida.append(
                    {
                        "dataset": ligacao.dataset,
                        "coluna": ligacao.coluna,
                        "dominio": ligacao.dominio,
                        "codigo": codigo,
                        "uf": lugar,
                        "ano": ano,
                        "antes": p0,
                        "depois": p1,
                        "par": min(pares)[1] if pares else "",
                        "sinal": "+" if p1 > p0 else "-",
                    }
                )
    return saida + _surtos(ligacao, contagem, rotulo_de)


def _surtos(ligacao: Ligacao, contagem: dict, rotulo_de: dict) -> list[dict]:
    """Código usado numa UF, em alguns anos, muito acima do resto (ver constantes)."""
    pais = contagem.get("*", {})
    saida = []
    for uf, por_ano in contagem.items():
        totais = {a: sum(d.values()) for a, d in por_ano.items()}
        anos = [a for a, total in totais.items() if total >= _LINHAS_DO_ANO_NA_UF]
        if uf == "*" or len(anos) < 2:
            continue
        for codigo in {c for a in anos for c in por_ano[a]}:
            if rotulo_de[codigo] is None:
                continue
            fracao = {a: por_ano[a].get(codigo, 0) / totais[a] for a in anos}
            menor = min(fracao.values())
            for ano in anos:
                n, p = por_ano[ano].get(codigo, 0), fracao[ano]
                fora = sum(pais[ano].values()) - totais[ano]
                resto = (pais[ano].get(codigo, 0) - n) / fora if fora else p
                if (
                    n >= _LINHAS_DO_SALTO
                    and p >= _SALTO_SUMICO
                    and p >= _SURTO_RAZAO * max(resto, menor)
                ):
                    saida.append(
                        {
                            "dataset": ligacao.dataset,
                            "coluna": ligacao.coluna,
                            "dominio": ligacao.dominio,
                            "codigo": codigo,
                            "uf": uf,
                            "ano": ano,
                            "antes": menor,
                            "depois": p,
                            "par": "",
                            "sinal": "s",
                        }
                    )
    return saida


def resumir_saltos(achados: list[dict]) -> list[dict[str, object]]:
    """Uma linha por código: onde e quando saltou, o maior salto e os pares."""
    por_codigo: dict[tuple, list[dict]] = defaultdict(list)
    for x in achados:
        chave = (x["dataset"], x["coluna"], x["dominio"], x["codigo"])
        por_codigo[chave].append(x)
    saida = []
    for chave, xs in sorted(por_codigo.items()):
        maior = max(
            xs, key=lambda x: (abs(x["depois"] - x["antes"]), x["uf"], x["ano"])
        )
        saida.append(
            dict(zip(("dataset", "coluna", "dominio", "codigo"), chave, strict=True))
            | {
                "onde": "*"
                if chave[1] in CADASTRO
                else " ".join(
                    sorted({f"{x['uf']}:{x['ano']}{x['sinal']}" for x in xs})
                ),
                "maior": (
                    f"{maior['uf']} {maior['ano']}: "
                    f"{maior['antes']:.1%} > {maior['depois']:.1%}"
                ),
                "pares": " ".join(sorted({x["par"] for x in xs if x["par"]})[:6]),
            }
        )
    return saida


def por_uf_e_ano(linhas: pl.LazyFrame, coluna: str) -> pl.DataFrame:
    """``uf`` (do arquivo de origem), ``ano``, ``valor`` e ``n`` da coluna.

    Uma leitura por coluna: agrupar várias juntas multiplica as combinações e
    estoura a memória nos conjuntos grandes.
    """
    return (
        linhas.group_by(
            pl.col("_origem").str.extract(r"-([a-z]{2})$").fill_null("").alias("uf"),
            pl.col("ano").cast(pl.Int32),
            pl.col(coluna).cast(pl.String).alias("valor"),
        )
        .agg(n=pl.len())
        .collect(engine="streaming")
    )


@dataclass(frozen=True)
class Cruzamento:
    """Variável do mesmo registro que confirma o rótulo de um código.

    ``confirma`` é verdadeiro na linha em que a outra variável concorda com o rótulo.
    ``codigos`` restringe o cruzamento (vazio: todos os preenchidos) e ``desde`` e
    ``ate`` (anos), a época em que o rótulo é o que a expressão descreve.
    """

    dataset: str
    coluna: str
    confirma: pl.Expr
    codigos: tuple[str, ...] = ()
    desde: int | None = None
    ate: int | None = None


def _preenchido(coluna: str) -> pl.Expr:
    """Há valor de fato: nem nulo, nem branco, nem só zeros."""
    valor = pl.col(coluna).cast(pl.String).str.strip_chars().str.strip_chars_start("0")
    return valor.fill_null("") != ""


def _cruzamentos() -> tuple[Cruzamento, ...]:
    apac, autorizacao = "numero_apac_legado", "numero_autorizacao"
    doc, cobranca = "codigo_instrumento_registro", "codigo_cobranca"
    saida = pl.col("codigo_motivo_saida")
    mortes = ["41", "42", "43", "65", "66", "67"]
    achados = [
        Cruzamento("sia-pa", doc, _preenchido(apac), ("A",), ate=2007),
        Cruzamento("sia-pa", doc, ~_preenchido(apac), ("B",), ate=2007),
        Cruzamento("sia-pa", doc, _preenchido(autorizacao), ("P", "S"), desde=2008),
        Cruzamento(
            "sih-rd",
            cobranca,
            pl.col("obito") == pl.col(cobranca).str.slice(0, 1).is_in(["4", "5"]),
            ate=2007,
        ),
        Cruzamento(
            "sih-rd",
            cobranca,
            pl.col("obito") == pl.col(cobranca).is_in(mortes),
            desde=2008,
        ),
        Cruzamento(
            "sih-rj",
            cobranca,
            pl.col("obito") == pl.col(cobranca).is_in(mortes),
            desde=2008,
        ),
    ]
    for apac_de in ("ab", "abo", "acf", "ad", "am", "an", "aq", "ar", "atd"):
        confirma = (
            pl.when(saida.str.starts_with("1"))
            .then(pl.col("indicador_alta") == "1")
            .when(saida.str.starts_with("2"))
            .then(pl.col("indicador_permanencia") == "1")
            .otherwise(True)
        )
        achados.append(Cruzamento(f"sia-{apac_de}", "codigo_motivo_saida", confirma))
    grau, mantenedora = "codigo_grau_dependencia", "cnpj_mantenedora"
    achados += [
        Cruzamento("cnes-st", grau, _preenchido(mantenedora), ("3",)),
        Cruzamento("cnes-st", grau, ~_preenchido(mantenedora), ("1",)),
    ]
    for dataset in ("siscolo-cc", "siscolo-hc", "sismama-cm", "sismama-hm"):
        onde = "prestador" if dataset.startswith("sismama") else "laboratorio"
        for de, municipio in (
            ("residencia", "codigo_municipio_residencia_paciente"),
            ("unidade_solicitante", "codigo_municipio_unidade_solicitante"),
            ("laboratorio", f"codigo_municipio_{onde}"),
        ):
            coluna = f"codigo_regiao_{de}"
            confirma = pl.col(coluna) == pl.col(municipio).str.slice(0, 1)
            # município em branco não confirma nem desmente
            confirma = confirma | ~_preenchido(municipio)
            achados.append(Cruzamento(dataset, coluna, confirma))
    return tuple(achados)


CRUZAMENTOS = _cruzamentos()

#: Fração de linhas desmentidas a partir da qual o mês falha, e o mínimo de linhas.
_FRACAO_DESMENTIDA = 0.01
_LINHAS_DESMENTIDAS = 100


def cruzar(linhas: pl.LazyFrame, cruzamento: Cruzamento) -> list[dict[str, object]]:
    """Total por código (``mes`` = ``*``) e uma linha por mês em que ele falha."""
    coluna = cruzamento.coluna
    periodo = (
        pl.concat_str(
            pl.col("ano").cast(pl.String),
            pl.col("mes").cast(pl.String).str.zfill(2),
            separator="-",
        )
        if "mes" in linhas.collect_schema().names()
        else pl.col("ano").cast(pl.String)
    )
    filtro = pl.col(coluna).str.strip_chars() != ""
    if cruzamento.codigos:
        filtro &= pl.col(coluna).is_in(list(cruzamento.codigos))
    if cruzamento.desde:
        filtro &= pl.col("ano").cast(pl.Int32) >= cruzamento.desde
    if cruzamento.ate:
        filtro &= pl.col("ano").cast(pl.Int32) <= cruzamento.ate
    meses = (
        linhas.filter(filtro)
        .group_by(pl.col(coluna).alias("codigo"), periodo.alias("mes"))
        .agg(
            pl.len().alias("linhas"),
            (~cruzamento.confirma.fill_null(False)).sum().alias("sem_confirmacao"),
        )
        .sort("codigo", "mes")
        .collect(engine="streaming")
    )
    chave = {"dataset": cruzamento.dataset, "coluna": coluna}
    totais = meses.group_by("codigo").agg(pl.col("linhas", "sem_confirmacao").sum())
    falhas = meses.filter(
        (pl.col("sem_confirmacao") >= _LINHAS_DESMENTIDAS)
        & (pl.col("sem_confirmacao") > _FRACAO_DESMENTIDA * pl.col("linhas"))
    )
    return [{**chave, **x} for x in totais.with_columns(mes=pl.lit("*")).to_dicts()] + [
        {**chave, **x} for x in falhas.to_dicts()
    ]


def por_tabela(periodos: Iterable[Ligacao]) -> list[list[Ligacao]]:
    """Os períodos agrupados por coluna, tabela e recorte, o mais recente na frente."""
    grupos: dict[tuple, list[Ligacao]] = defaultdict(list)
    for x in periodos:
        chave = (x.coluna, x.dominio, x.posicao, x.tamanho)
        grupos[chave].append(x)
    return [sorted(g, key=lambda x: x.anos, reverse=True) for g in grupos.values()]


def saltos_do_lake(
    dados: Path,
    dominios: Dominios,
    datasets: Sequence[str],
    erro: Callable[[str], None],
) -> list[dict[str, object]]:
    """:func:`saltos` de toda ligação por época dos ``datasets``, lidos do lake."""
    achados: list[dict[str, object]] = []
    for dataset_id in sorted(datasets):
        periodos = [x for x, _ in ligacoes(dataset_id) if x.por_epoca]
        if not periodos:
            continue
        print("saltos", dataset_id, file=sys.stderr, flush=True)
        arquivos = sorted((dados / dataset_id).rglob("*.parquet"))
        if not arquivos:
            erro(f"sem dados de {dataset_id} em {dados}")
        linhas = pl.concat(
            [pl.scan_parquet(a, hive_partitioning=True) for a in arquivos],
            how="diagonal_relaxed",
        )
        presentes = linhas.collect_schema().names()
        periodos = [x for x in periodos if x.coluna in presentes]
        lidas: dict[str, pl.DataFrame] = {}
        for grupo in por_tabela(periodos):
            ligacao = grupo[0]
            if ligacao.coluna not in lidas:
                lidas[ligacao.coluna] = por_uf_e_ano(linhas, ligacao.coluna)
            usada = dominios.tabela(ligacao.dominio, ligacao.referencia)
            achados += saltos(ligacao, usada, lidas[ligacao.coluna], grupo)
    return achados


def _sem_controle(valor: object) -> str:
    return re.sub(r"[\t\r\n]+", " ", str(valor))


def _tsv(
    caminho: Path, colunas: Sequence[str], linhas: list[dict[str, object]]
) -> None:
    texto = ["\t".join(colunas)]
    texto += ["\t".join(_sem_controle(x[c]) for c in colunas) for x in linhas]
    caminho.write_text("\n".join(texto) + "\n", "utf-8")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("auxiliar", type=Path)
    ap.add_argument("dominios", type=Path)
    ap.add_argument("contagens", type=Path)
    ap.add_argument(
        "--dados", type=Path, required=True, help="lake dos dados, para os cruzamentos"
    )
    ap.add_argument("--saida", type=Path, default=Path("tests/fixtures/dominios"))
    ap.add_argument(
        "--categorias",
        type=Path,
        default=Path("tests/fixtures/dominios/categorias_sinan.tsv"),
        help="categorias dos dicionários oficiais do SINAN",
    )
    ap.add_argument("--detalhe", type=Path, help="conflitos com exemplos, para ler")
    ap.add_argument("--dataset", action="append")
    args = ap.parse_args(argv)

    dominios = Dominios(args.dominios)
    pacotes: dict[str, Pacotes] = {}
    feitas: list[dict[str, object]] = []
    achados: list[dict[str, object]] = []
    genericos: list[dict[str, object]] = []
    recortes: list[dict[str, object]] = []
    buracos: list[dict[str, object]] = []
    oficiais = categorias(args.categorias)
    for dataset_id in sorted(args.dataset or META_DATASETS):
        do_dataset = ligacoes(dataset_id)
        if not do_dataset:
            continue
        print(dataset_id, file=sys.stderr, flush=True)
        sistema = dataset_id.split("-", 1)[0]
        if sistema not in pacotes:
            pacotes[sistema] = Pacotes(args.auxiliar, sistema)
            if not pacotes[sistema].tabelas:
                ap.error(f"sem pacotes de {sistema} em {args.auxiliar / sistema}")
        arquivo = args.contagens / f"{dataset_id}.parquet"
        lidas: dict[str, list[tuple[str, int, int]]] = {}
        epocas: dict[str, list[Ligacao]] = defaultdict(list)
        for ligacao, campos in do_dataset:
            if ligacao.coluna not in lidas:
                lidas[ligacao.coluna] = (
                    contagens(arquivo, ligacao.coluna) if arquivo.is_file() else []
                )
            if ligacao.por_epoca:
                epocas[ligacao.coluna].append(ligacao)
            valores = do_periodo(ligacao, lidas[ligacao.coluna])
            usada = dominios.tabela(ligacao.dominio, ligacao.referencia)
            tabela = ligacao.dominio.partition("/")[2].removeprefix("online_")
            candidatas = [
                (c, pacotes[sistema].tabelas[c.pacote, c.tabela])
                for c in pacotes[sistema].candidatas(
                    dataset_id, campos, tabela, ligacao.posicao
                )
                if not ligacao.por_epoca or _sobrepoe(ligacao, sistema, c.pacote)
            ]
            achados += conflitos_da_ligacao(ligacao, usada, candidatas, valores)
            achados += sinais_por_ano(ligacao, usada, valores)
            genericos += genericos_da_ligacao(
                ligacao, usada, valores, oficiais.get((dataset_id, ligacao.coluna), {})
            )
            if achado := recorte_da_ligacao(ligacao, usada, valores):
                recortes.append(achado)
            preenchidos = sum(n for v, _, n in valores if v.strip())
            rotulados = sum(
                n
                for v, _, n in valores
                if recorte(v, ligacao.posicao, ligacao.tamanho, usada.largura)
                in usada.rotulos
            )
            feitas.append(
                {
                    "dataset": dataset_id,
                    "coluna": ligacao.coluna,
                    "dominio": ligacao.dominio,
                    "posicao": ligacao.posicao or "",
                    "tamanho": ligacao.tamanho or "",
                    "desde": ligacao.desde or "",
                    "ate": ligacao.ate or "",
                    "preenchidos": preenchidos,
                    "rotulados": rotulados,
                    "bordas": bordas(ligacao, usada, valores),
                }
            )
        for coluna, periodos in epocas.items():
            if achado := buraco(periodos, lidas[coluna]):
                buracos.append(achado)
    cruzados: list[dict[str, object]] = []
    for cruzamento in CRUZAMENTOS:
        if args.dataset and cruzamento.dataset not in args.dataset:
            continue
        print("cruzamento", cruzamento.dataset, cruzamento.coluna, file=sys.stderr)
        arquivos = sorted((args.dados / cruzamento.dataset).rglob("*.parquet"))
        if not arquivos:
            ap.error(f"sem dados de {cruzamento.dataset} em {args.dados}")
        # um scan por arquivo: coluna que só existe em parte dos anos fica nula
        linhas = pl.concat(
            [pl.scan_parquet(a, hive_partitioning=True) for a in arquivos],
            how="diagonal_relaxed",
        )
        cruzados += cruzar(linhas, cruzamento)
    saltados = resumir_saltos(
        saltos_do_lake(args.dados, dominios, args.dataset or META_DATASETS, ap.error)
    )
    args.saida.mkdir(parents=True, exist_ok=True)
    _tsv(
        args.saida / "saltos.tsv",
        "dataset coluna dominio codigo onde maior pares".split(),
        saltados,
    )
    _tsv(
        args.saida / "cruzamentos.tsv",
        "dataset coluna codigo mes linhas sem_confirmacao".split(),
        sorted(cruzados, key=lambda x: (x["dataset"], x["coluna"], x["codigo"])),
    )
    _tsv(
        args.saida / "ligacoes_conferidas.tsv",
        (
            "dataset coluna dominio posicao tamanho desde ate "
            "preenchidos rotulados bordas"
        ).split(),
        feitas,
    )
    _tsv(args.saida / "buracos.tsv", "dataset coluna anos registros".split(), buracos)
    _tsv(
        args.saida / "rotulos_genericos.tsv",
        (
            "dataset coluna dominio codigo bruto registros fracao rotulo dicionario"
        ).split(),
        genericos,
    )
    _tsv(
        args.saida / "recortes.tsv",
        "dataset coluna dominio recorte largura cortado zerado exemplos".split(),
        recortes,
    )
    colunas = "dataset coluna dominio candidata registros anos".split()
    _tsv(args.saida / "conflitos.tsv", colunas, achados)
    if args.detalhe:
        mais = "comparados codigos codigos_comparados linha_def exemplos".split()
        _tsv(args.detalhe, [*colunas, *mais], achados)
    print(
        f"ligacoes={len(feitas)} conflitos={len(achados)} genericos={len(genericos)} "
        f"recortes={len(recortes)}",
        file=sys.stderr,
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
