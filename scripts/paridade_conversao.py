"""Paridade da conversão: código antigo (``origin/main``) contra o do ramo.

Para uma amostra estratificada de arquivos brutos (somente leitura), converte cada
arquivo com os dois códigos e compara coluna a coluna. Toda diferença tem de caber numa
categoria intencional (``CATEGORIAS``); o resto é "sem explicação" e reprova a execução,
como reprova qualquer arquivo recusado pelo código novo.

O que o script confere, além de "mudou por uma razão conhecida":

- **Datas.** Cada coluna ``date`` do contrato novo é recalculada por um analisador
  independente (``analisar_data``, escrito aqui, que não importa o motor) a partir do
  texto que o leitor entregou, com o ``formato`` (na ordem), o ``pivo_ano``, as
  ``sentinelas`` e a faixa ``data_minima``/``data_maxima`` DECLARADOS no contrato.
  Século
  errado, ambiguidade de sete dígitos e formato trocado dão diferença sem explicação.
- **Teto de nulos.** A fração de valores preenchidos que viram nulos por coluna e por
  arquivo tem de caber no teto de ``paridade_tetos.json`` (padrão e exceções por coluna,
  com a medição da Fase 0 que as justifica). Coluna toda nula por formato errado estoura
  qualquer teto abaixo de 1,0.
- **Idade.** As três colunas de idade são recalculadas por uma implementação
  independente (``idade_esperada``) para todas as famílias (SIM, SINAN, SIH, SIA APAC,
  SIA-PS/SAD, CIH, CIHA, SIA-PA e PO), linha a linha.

Passos (``uv run python scripts/paridade_conversao.py <passo> ...``):

- ``preparar --saida DIR``: extrai o código de ``origin/main`` em ``DIR/antigo``;
- ``amostrar --raiz RAW --saida amostra.json``: escolhe os arquivos (por período,
  uma UF grande por dataset, eras antigas com pelo menos 6 arquivos e os conjuntos que o
  ensaio recusou);
- ``converter --lado antigo|novo --amostra amostra.json --saida DIR``;
- ``comparar --amostra amostra.json --antigo DIR --novo DIR [--resultado ARQ]``;
- ``gerar-lista``: regenera ``paridade_diferencas.json`` dos contratos;
- ``tudo --raiz RAW --saida DIR``: os passos acima, com 4 processos e ``nice``.

``paridade_diferencas.json`` é a lista versionada das diferenças de contrato
(``comparar`` falha se ela estiver velha); ``paridade_resultado.json`` é o resumo da
última execução.
"""

from __future__ import annotations

import argparse
import collections
import concurrent.futures
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path
from typing import Any

AQUI = Path(__file__).resolve().parent
REPO = AQUI.parent
LISTA = AQUI / "paridade_diferencas.json"
TETOS = AQUI / "paridade_tetos.json"
RESULTADO = AQUI / "paridade_resultado.json"


def _analytics_src() -> Path:
    """``ANALYTICS_SRC``, ou o ``quantilica-analytics`` ao lado deste repositório.

    O worktree ``datasus-dominios`` vem antes da cópia principal, que pode não ter ainda
    o que estes contratos usam.
    """
    if definido := os.environ.get("ANALYTICS_SRC"):
        return Path(definido)
    for pasta in REPO.parents:
        irmao = pasta / "quantilica-analytics"
        for src in (irmao / ".worktrees" / "datasus-dominios" / "src", irmao / "src"):
            if src.is_dir():
                return src
    return REPO.parent / "quantilica-analytics" / "src"


ANALYTICS_SRC = _analytics_src()

#: Os 16 conjuntos com arquivos recusados no ensaio de 24 e 25/12/2026.
RECUSADOS = (
    "cnes-st sia-ar sia-aq sia-ps sia-an cnes-hb sia-ad sia-atd cnes-gm siscolo-hc "
    "sia-am sia-sad sia-acf sia-ab cnes-rc sia-abo"
).split()
#: Eras antigas que a amostra tem de cobrir: (nome, dataset, anos, mínimo de arquivos).
ERAS = (
    ("sih-1992-1997", r"^sih-rd$", (1992, 1997), 8),
    ("sim-cid09", r"^sim-.*-cid09$", (1979, 1995), 8),
    ("sinan-2000-2006", r"^sinan-", (2000, 2006), 8),
    ("sia-1994-1999", r"^sia-pa$", (1994, 1999), 8),
)
#: UFs grandes: cada dataset com arquivo por UF ganha um arquivo de uma delas.
UF_GRANDES = ("sp", "mg", "rj", "ba", "rs", "pr", "pe", "ce")
#: Lista global de sentinelas do código antigo (``SENTINEL_NULLS``).
SENTINELAS_ANTIGAS = {
    "", " ", "  ", "   ", "NA", "null", "NULL", "None", "none",
    "999999", "99999999", "00000000",
}  # fmt: skip
CATEGORIAS = {
    "sentinela_deixou_de_anular": "valor da lista global antiga que voltou como código",
    "data_fora_da_faixa": "data válida fora de [data_minima, data_maxima] virou nula",
    "texto_promovido_a_data": "coluna texto_* promovida a date, valor conferido",
    "texto_nao_converte": "coluna promovida a date: texto que não é data, nulo",
    "formato_por_era": "data que o contrato antigo não lia (AAMMDD, dia sem zero...)",
    "tipo_alterado": "coluna de tipo alterado (CONSULTAS: int32 para string)",
    "coluna_renomeada": "mesma coluna com nome novo (texto_* promovidas)",
    "coluna_nova": "coluna derivada nova (idade, data_*), conferida por recálculo",
    "texto_virou_derivada": "data rebaixada a texto com a data derivada ao lado",
    "arquivo_antes_recusado": "recusado pelo código antigo e convertido pelo novo",
}  # fmt: skip


# --------------------------------------------------------------------------------------
# preparar / amostrar


def preparar(saida: Path, base: str = "origin/main") -> Path:
    """Extrai o código de ``base`` em ``saida/antigo`` e copia o módulo nativo."""
    destino = saida / "antigo"
    if destino.exists():
        shutil.rmtree(destino)
    destino.mkdir(parents=True)
    tar = subprocess.run(
        ["git", "-C", str(REPO), "archive", base, "src"],
        check=True,
        capture_output=True,
    ).stdout
    subprocess.run(["tar", "-x", "-C", str(destino)], input=tar, check=True)
    for so in (REPO / "src" / "datasus_fetcher").glob("*.so"):
        shutil.copy(so, destino / "src" / "datasus_fetcher" / so.name)
    return destino


def _atuais(pasta: Path) -> list[Path]:
    """Arquivos de dados da pasta do dataset, só a versão mais nova de cada um."""
    achados: dict[str, Path] = {}
    for p in pasta.rglob("*"):
        if not p.is_file() or p.name.endswith((".manifest.json", ".tmp")):
            continue
        k = p.name.split("@")[0]
        if k not in achados or p.name > achados[k].name:
            achados[k] = p
    return sorted(achados.values())


def _ano(p: Path) -> int:
    return int(p.parent.name[:4])


def _uf(p: Path) -> str | None:
    m = re.search(r"-([a-z]{2})@", p.name)
    return m[1] if m else None


def _espalhar(itens: list[Path], n: int) -> list[Path]:
    """``n`` itens espaçados por igual (todos se houver menos)."""
    if len(itens) <= n:
        return list(itens)
    return [itens[min(int(i * len(itens) / n), len(itens) - 1)] for i in range(n)]


def amostrar(  # noqa: C901
    raiz: Path,
    periodos: int = 9,
    extra: int = 14,
    teto_mb: int = 24,
    grande_mb: int = 40,
) -> list[dict[str, Any]]:
    """Lista ``[{"dataset", "arquivo", "motivo": [...]}]``, estratificada."""
    mb = 2**20
    itens: dict[str, dict[str, Any]] = {}

    def somar(ds: str, p: Path, motivo: str) -> None:
        item = itens.setdefault(
            str(p), {"dataset": ds, "arquivo": str(p), "motivo": []}
        )
        if motivo not in item["motivo"]:
            item["motivo"].append(motivo)

    por_dataset: dict[str, list[Path]] = {}
    for pasta in sorted(p for p in raiz.iterdir() if p.is_dir()):
        ds = pasta.name
        if ds.startswith("_") or ds == "base-territorial-mapas":
            continue
        arquivos = _atuais(pasta)
        if arquivos:
            por_dataset[ds] = arquivos
    for ds, arquivos in por_dataset.items():
        por_periodo: dict[str, list[Path]] = collections.defaultdict(list)
        for a in arquivos:
            por_periodo[a.parent.name].append(a)
        nomes = sorted(por_periodo)
        n = extra if ds in RECUSADOS else periodos
        passo = max(len(nomes) / n, 1)
        for per in sorted(
            {nomes[min(int(i * passo), len(nomes) - 1)] for i in range(n)}
        ):
            arqs = sorted(por_periodo[per], key=lambda p: p.stat().st_size)
            cand = arqs[: max(len(arqs) // 4, 1)]  # quartil inferior de tamanho
            cand = [c for c in cand if c.stat().st_size <= teto_mb * mb] or arqs[:1]
            if cand[0].stat().st_size <= teto_mb * mb:
                somar(
                    ds,
                    cand[len(cand) // 2],
                    "recusado-no-ensaio" if ds in RECUSADOS else "estrato",
                )
        # uma UF grande por dataset com arquivo por UF, no período do meio
        grandes = [a for a in arquivos if _uf(a) in UF_GRANDES]
        if grandes:
            meio = sorted({a.parent.name for a in grandes})
            alvo = meio[len(meio) // 2]
            doperiodo = [a for a in grandes if a.parent.name == alvo]
            doperiodo = [a for a in doperiodo if a.stat().st_size <= grande_mb * mb]
            if doperiodo:
                escolhido = max(doperiodo, key=lambda p: p.stat().st_size)
                somar(ds, escolhido, "uf-grande")
    for nome, rx, (a0, a1), minimo in ERAS:
        cand = [
            a
            for ds, arqs in sorted(por_dataset.items())
            if re.match(rx, ds)
            for a in arqs
            if a0 <= _ano(a) <= a1 and a.stat().st_size <= grande_mb * mb
        ]
        cand.sort(key=lambda p: (p.parent.name, p.name))
        pequenos = [a for a in cand if a.stat().st_size <= teto_mb * mb]
        for a in _espalhar(pequenos, minimo):
            somar(a.parent.parent.name, a, f"era:{nome}")
        for a in _espalhar([a for a in cand if _uf(a) in UF_GRANDES], 2):
            somar(a.parent.parent.name, a, f"era:{nome}")
    return list(itens.values())


# --------------------------------------------------------------------------------------
# converter (um lado)


def _converter(
    lado: str, amostra: list[dict], saida: Path, fatia: tuple[int, int]
) -> None:
    from datasus_fetcher import _decode_pool, lake_contratos

    saida.mkdir(parents=True, exist_ok=True)
    for i, item in enumerate(amostra):
        if i % fatia[1] != fatia[0]:
            continue
        ds, path = item["dataset"], Path(item["arquivo"])
        meta: dict[str, Any] = {"indice": i, "dataset": ds, "arquivo": str(path)}
        if path.suffix.lower() not in (".dbc", ".dbf"):
            meta["pulado"] = "não é DBC/DBF (bases entram pelo conversor inteiro)"
            (saida / f"{i}.json").write_text(json.dumps(meta))
            continue
        pre = saida / f"{i}.pre.parquet"
        tipado = saida / f"{i}.typed.parquet"
        erro, _ = _decode_pool.decode_to_parquet(str(path), ds, str(pre), None)
        if erro is None:
            shutil.copy(pre, tipado)
            try:
                contrato = (
                    lake_contratos.contrato_do_arquivo(ds, path)
                    if lado == "novo"
                    else lake_contratos.contrato(ds)
                )
                nulos, _rel, ausentes = lake_contratos.conform_staged_parquet(
                    tipado, contrato
                )
                meta.update(cast_nulls=nulos, ausentes=ausentes)
            except Exception as exc:  # recusa do contrato
                erro = str(exc).strip() or repr(exc)
                tipado.unlink(missing_ok=True)
        if lado == "antigo":
            pre.unlink(missing_ok=True)  # só o lado novo usa o texto de entrada
        meta["erro"] = erro
        (saida / f"{i}.json").write_text(json.dumps(meta))


# --------------------------------------------------------------------------------------
# lista de diferenças de contrato


def _contrato_toml(pasta_src: Path, ds: str) -> dict:
    caminho = pasta_src / "datasus_fetcher" / "contratos" / f"{ds}.columns.toml"
    return tomllib.loads(caminho.read_text(encoding="utf-8"))


def gerar_lista(antigo_src: Path, novo_src: Path) -> dict:
    """Diferenças de contrato entre o código antigo e o novo, por dataset."""
    lista: dict[str, Any] = {
        "sentinelas_antigas": sorted(SENTINELAS_ANTIGAS),
        "categorias": CATEGORIAS,
        "datasets": {},
    }
    for caminho in sorted((novo_src / "datasus_fetcher" / "contratos").glob("*.toml")):
        ds = caminho.name.removesuffix(".columns.toml")
        novo = tomllib.loads(caminho.read_text(encoding="utf-8"))
        try:
            antigo = _contrato_toml(antigo_src, ds)
        except FileNotFoundError:
            continue
        por_fonte = {c["nome_na_fonte"][0]: c for c in antigo["coluna"]}
        item: dict[str, Any] = {"renomeadas": {}, "tipo": {}, "novas": [], "faixa": {}}
        usadas = set()
        for c in novo["coluna"]:
            fonte = c["nome_na_fonte"][0]
            velho = por_fonte.get(fonte)
            if velho is None:
                item["novas"].append(c["nome"])
                continue
            usadas.add(fonte)
            if velho["nome"] != c["nome"]:
                item["renomeadas"][velho["nome"]] = c["nome"]
            if velho["tipo"] != c["tipo"]:
                item["tipo"][c["nome"]] = [velho["tipo"], c["tipo"]]
            if "data_minima" in c:
                item["faixa"][c["nome"]] = [c["data_minima"], c.get("data_maxima")]
        item["removidas"] = [
            c["nome"] for c in antigo["coluna"] if c["nome_na_fonte"][0] not in usadas
        ]
        lista["datasets"][ds] = item
    return lista


# --------------------------------------------------------------------------------------
# analisador de datas independente do motor

_ANO4 = r"[1-9][0-9]{3}"
_FORMATOS_DATA: dict[str, tuple[re.Pattern[str], str]] = {
    # nome: (regex, ordem dos grupos: a=ano, m=mês, d=dia, A=ano de dois dígitos)
    "ymd": (re.compile(rf"({_ANO4})[/.-]([0-9]{{1,2}})[/.-]([0-9]{{1,2}})"), "amd"),
    "ymd8": (re.compile(rf"({_ANO4})([0-9]{{2}})([0-9]{{2}})"), "amd"),
    "dmy": (re.compile(rf"([0-9]{{1,2}})[/.-]([0-9]{{1,2}})[/.-]({_ANO4})"), "dma"),
    "dmy2": (re.compile(r"([0-9]{1,2})[/.-]([0-9]{1,2})[/.-]([0-9]{2})"), "dmA"),
    "aaaamm": (re.compile(rf"({_ANO4})[/.-]?([0-9]{{2}})"), "am"),
    "aamm": (re.compile(r"([0-9]{2})([0-9]{2})"), "Am"),
    "aammdd": (re.compile(r"([0-9]{2})([0-9]{2})([0-9]{2})"), "Amd"),
    "ddmmaaaa": (re.compile(rf"([0-9]{{2}})([0-9]{{2}})({_ANO4})"), "dma"),
    "dmmaaaa": (re.compile(r"([0-9])([0-9]{2})((?:19|20)[0-9]{2})"), "dma"),
}
_ALIAS = {"ymd": ("ymd", "ymd8")}


def _uma_data(fmt: str, texto: str, pivo: int | None) -> dt.date | None:
    for nome in _ALIAS.get(fmt, (fmt,)):
        rx, ordem = _FORMATOS_DATA[nome]
        m = rx.fullmatch(texto)
        if not m:
            continue
        v = dict(zip(ordem, m.groups(), strict=True))
        if "A" in v:
            assert pivo is not None, f"formato {fmt} sem pivo_ano"
            yy = int(v["A"])
            ano = 2000 + yy if yy < pivo else 1900 + yy
        else:
            ano = int(v["a"])
        try:
            return dt.date(ano, int(v["m"]), int(v.get("d", 1)))
        except ValueError:
            return None
    return None


def analisar_data(
    texto: Any, col: dict, geracao: dt.date | None
) -> tuple[set[dt.date | None], bool]:
    """Datas aceitáveis para ``texto`` conforme a coluna ``col`` do contrato.

    Devolve ``(conjunto, sentinela)``: o conjunto tem a data com a faixa aplicada a cada
    formato e a com a faixa aplicada depois do primeiro formato que reconhece o texto
    (as duas leituras que o motor admite); ``sentinela`` diz que o texto é sentinela.
    """
    if texto is None:
        return {None}, False
    if isinstance(texto, dt.datetime):
        texto = texto.date()
    minimo = dt.date.fromisoformat(col["data_minima"]) if "data_minima" in col else None
    mx = col.get("data_maxima")
    maximo = geracao if mx == "geracao" else (dt.date.fromisoformat(mx) if mx else None)

    def dentro(d: dt.date | None) -> dt.date | None:
        if d is None:
            return None
        if minimo and d < minimo:
            return None
        if maximo and d > maximo:
            return None
        return d

    if isinstance(texto, dt.date):
        return {dentro(texto)}, False
    texto = str(texto).strip()
    if texto == "":
        return {None}, False
    if texto in col.get("sentinelas", []):
        return {None}, True
    formatos = col["formato"]
    formatos = [formatos] if isinstance(formatos, str) else formatos
    pivo = col.get("pivo_ano")
    cruas = [_uma_data(f, texto, pivo) for f in formatos]
    por_formato = next((x for x in map(dentro, cruas) if x is not None), None)
    primeira = next((x for x in cruas if x is not None), None)
    return {por_formato, dentro(primeira)}, False


# --------------------------------------------------------------------------------------
# idade independente do leitor


def _decodificar(
    u: int | None, q: int | None, *, sim_sinan: bool, cem: bool, meses: int
) -> tuple[str | None, int | None, int | None]:
    nomes = {0: "minutos", 1: "horas", 2: "dias", 3: "meses", 4: "anos", 5: "anos"}
    if u is None or q is None:
        return None, None, None
    if sim_sinan and u == 4 and q == 0:  # 400 e 4000: menor de um ano, unidade ignorada
        return None, None, 0
    faixa = {0: (1, 59), 1: (0, 23), 2: (0, 30), 3: (0, meses), 4: (1, 99), 5: (0, 30)}
    if u == 4 and not cem:
        faixa[4] = (1, 130)  # SINAN: 4100 a 4130
    if u not in faixa or (u == 5 and not cem):
        return None, None, None
    lo, hi = faixa[u]
    if not lo <= q <= hi:
        return None, None, None
    total = q + 100 if u == 5 else q
    anos = total if u >= 4 else 0
    if anos > 130:
        return None, None, None
    return nomes[u], total, anos


def _inteiro(texto: Any, digitos: int) -> int | None:
    t = "" if texto is None else str(texto).strip()
    return int(t) if re.fullmatch(rf"[0-9]{{{digitos}}}", t) else None


_DOIS = {
    r"^(sih-rd|sih-rj|cih-cr|ciha)$": ("cod_idade", "idade"),
    r"^sia-(ab|abo|acf|ad|am|an|aq|ar|atd)$": ("ap_coidade", "ap_nuidade"),
    r"^sia-(ps|sad)$": ("tpidadepac", "idadepac"),
}


def campos_idade(ds: str) -> tuple[str, tuple[str, ...]] | None:
    """``(família, campos do bruto)`` do dataset, ou ``None`` se não codifica idade."""
    if ds.startswith("sim-"):
        return "sim", ("idade",)
    if ds.startswith("sinan-") and ds not in ("sinan-espo", "sinan-ntra", "sinan-sdta"):
        return "sinan", ("nu_idade_n", "nu_idade")
    for rx, campos in _DOIS.items():
        if re.match(rx, ds):
            return ("truncada" if ds in ("cih-cr", "ciha") else "dois"), campos
    if ds == "sia-pa":
        return "anos", ("pa_idade",)
    if ds == "po":
        return "anos", ("idade",)
    return None


def idade_esperada(
    familia: str, valores: tuple[Any, ...]
) -> tuple[str | None, int | None, int | None]:
    """``(unidade, quantidade, anos)`` recalculados do bruto, por família."""
    if familia == "anos":
        v = _inteiro(valores[0], 3)
        return (None, None, v if v is not None and v <= 130 else None)
    if familia == "sim":
        t = _inteiro(valores[0], 3)
        if t is None:
            return None, None, None
        return _decodificar(t // 100, t % 100, sim_sinan=True, cem=True, meses=11)
    if familia == "sinan":
        letras = {"A": 4, "M": 3, "D": 2, "H": 1}
        for bruto in valores:
            t = "" if bruto is None else str(bruto).strip().upper()
            if re.fullmatch(r"[0-9]{4}", t):
                u, q = int(t[0]), int(t[1:])
            elif re.fullmatch(r"[AMDH][0-9]{3}", t):
                u, q = letras[t[0]], int(t[1:])
            else:
                continue
            r = _decodificar(u, q, sim_sinan=True, cem=False, meses=11)
            if r[2] is not None:
                return r
        return None, None, None
    # "dois" (SIH, SIA APAC) e "truncada" (CIH, CIHA)
    u = _inteiro(valores[0], 1)
    q = None
    t = "" if valores[1] is None else str(valores[1]).strip()
    if re.fullmatch(r"[0-9]+", t):
        q = int(t)
    unidade, qtd, anos = _decodificar(u, q, sim_sinan=False, cem=True, meses=12)
    if familia == "truncada" and u != 4:
        # IDADE de dois dígitos: sem quantidade de dias e meses; em 100+, só a dezena
        return unidade, None, None if u == 5 else anos
    return unidade, qtd, anos


# --------------------------------------------------------------------------------------
# comparar


_IGNORADO = re.compile(r"[0*\W]*|9{4,}|[0-9]{2,4}0000")
#: Marcadores de data ausente da Fase 0 (nota de medições 4.2): época do Excel e afins.
_PLACEHOLDERS = {"1899-12-30", "1899-12-31", "1900-01-01", "1111-11-11", "0001-01-01"}


def _ignorado(texto: str) -> bool:
    """Texto sem informação de data (só zeros, noves ou asteriscos, ou ano sem dia)."""
    return bool(_IGNORADO.fullmatch(texto)) or texto in _PLACEHOLDERS


def _como_texto(valor: Any) -> str | None:
    """O valor de entrada como texto (``Date`` nativo em ISO); ``None`` se ausente."""
    if valor is None:
        return None
    if isinstance(valor, dt.date):
        return valor.isoformat()
    return str(valor).strip()


def _parcial(texto: str, formatos: list[str]) -> bool:
    """Data parcial (dia ou mês zerado, só o ano, ano e mês), que a derivada anula."""
    if not texto.isdigit():
        return False
    if "aammdd" in formatos and len(texto) == 6:
        return texto[2:4] == "00" or texto[4:6] == "00"
    if len(texto) == 8:
        return "00" in (texto[0:2], texto[2:4], texto[4:6], texto[6:8])
    return len(texto) in (4, 6)


def _tetos() -> dict:
    return json.loads(TETOS.read_text(encoding="utf-8"))


def _teto(tetos: dict, ds: str, coluna: str) -> float:
    por = tetos["colunas"]
    for chave in (f"{ds}:{coluna}", coluna):
        if chave in por:
            return float(por[chave]["teto"])
    return float(tetos["padrao"])


def _conferir_datas(
    pre, tn, contrato_n: dict, ds: str, geracao, tetos: dict, nome_arq: str
) -> tuple[list[dict], dict[str, float]]:
    """Recalcula cada coluna ``date`` do contrato novo: erros e frações de nulos."""
    import polars as pl

    erros: list[dict] = []
    fracoes: dict[str, float] = {}
    for col in contrato_n["coluna"]:
        nome = col["nome"]
        if col["tipo"] != "date" or nome not in tn.columns:
            continue
        fonte = col["nome_na_fonte"][0].lower()
        if fonte not in pre.columns:
            continue
        pares = (
            pl.DataFrame({"t": pre[fonte], "v": tn[nome]})
            .group_by(["t", "v"])
            .len()
            .rows()
        )
        preenchidos = nulos = 0
        for t, v, n in pares:
            aceitas, sentinela = analisar_data(t, col, geracao)
            if v not in aceitas:
                erros.append(
                    {
                        "dataset": ds, "arquivo": nome_arq, "coluna": nome,
                        "texto": repr(t), "novo": repr(v),
                        "esperado": sorted(map(repr, aceitas)), "linhas": n,
                    }
                )  # fmt: skip
                continue
            ts = _como_texto(t)
            vazio = not ts
            sem_info = bool(ts) and _ignorado(ts)
            formatos = (
                [col["formato"]] if isinstance(col["formato"], str) else col["formato"]
            )
            parcial = bool(col.get("derivada") and ts and _parcial(ts, formatos))
            if not (vazio or sentinela or sem_info or parcial):
                preenchidos += n
                nulos += n if v is None else 0
        if preenchidos:
            fracoes[nome] = nulos / preenchidos
            teto = _teto(tetos, ds, nome)
            if fracoes[nome] > teto and preenchidos >= 20:
                erros.append(
                    {
                        "dataset": ds, "arquivo": nome_arq, "coluna": nome,
                        "motivo": f"nulos {fracoes[nome]:.4f} acima do teto {teto}",
                        "preenchidos": preenchidos,
                    }
                )  # fmt: skip
    return erros, fracoes


def _conferir_idades(pre, tn, ds: str, nome_arq: str) -> list[dict]:
    import polars as pl

    achado = campos_idade(ds)
    if achado is None or "idade_anos" not in tn.columns:
        return []
    familia, campos = achado
    if not all(c in pre.columns for c in campos[:1]):
        return []
    usados = [c for c in campos if c in pre.columns]
    frame = pl.DataFrame(
        {
            **{c: pre[c].cast(pl.String) for c in usados},
            "u": tn["idade_unidade"] if "idade_unidade" in tn.columns else None,
            "q": tn["idade_quantidade"] if "idade_quantidade" in tn.columns else None,
            "a": tn["idade_anos"],
        }
    )
    erros = []
    for linha in frame.group_by([*usados, "u", "q", "a"]).len().rows():
        entradas = tuple(linha[: len(usados)])
        if familia == "sinan" and len(usados) == 1:
            entradas = (
                (entradas[0], None)
                if usados[0] == "nu_idade_n"
                else (None, entradas[0])
            )
        u, q, a, n = linha[len(usados) :]
        esperado = idade_esperada(familia, entradas)
        if familia == "anos":
            obtido = (None, None, a)
            esperado = (None, None, esperado[2])
        else:
            obtido = (u, q, a)
        if obtido != esperado:
            erros.append(
                {
                    "dataset": ds, "arquivo": nome_arq, "coluna": "idade_*",
                    "entrada": repr(entradas), "novo": repr(obtido),
                    "esperado": repr(esperado), "linhas": n,
                }
            )  # fmt: skip
    return erros


def _classificar(  # noqa: PLR0911, PLR0913
    col, alvo, va, vb, tipos, eh_data, texto, tinha_sentinela
) -> str | None:
    """Categoria de uma diferença entre a coluna antiga ``va`` e a nova ``vb``."""
    if eh_data:
        # o valor novo já foi conferido contra o analisador independente
        if isinstance(va, str):
            return "texto_promovido_a_data" if vb is not None else "texto_nao_converte"
        if isinstance(va, dt.date) and vb is None:
            return "data_fora_da_faixa"
        if va is None and isinstance(vb, dt.date):
            return "formato_por_era"
        return None
    if va is None and isinstance(vb, str) and vb in SENTINELAS_ANTIGAS:
        return "sentinela_deixou_de_anular"
    if alvo in tipos and va is not None and vb is not None and str(va) == str(vb):
        return "tipo_alterado"
    if isinstance(va, dt.date) and isinstance(vb, str):
        return "texto_virou_derivada" if str(vb).strip() else None
    return None


def _comparar_arquivo(args: tuple) -> dict:  # noqa: C901, PLR0912, PLR0915
    import polars as pl

    i, item, antigo, novo, lista, tetos = args
    ds = item["dataset"]
    nome_arq = Path(item["arquivo"]).name
    r: dict[str, Any] = {
        "i": i, "dataset": ds, "estado": "comparado", "categorias": {},
        "erros": [], "fracoes": {}, "linhas": 0,
    }  # fmt: skip
    try:
        ma = json.loads((Path(antigo) / f"{i}.json").read_text())
        mn = json.loads((Path(novo) / f"{i}.json").read_text())
    except FileNotFoundError:
        r["estado"] = "ausente"
        return r
    if "pulado" in ma:
        r["estado"] = "pulado_base"
        return r
    if mn.get("erro"):
        r["estado"] = "recusado_novo"
        r["erros"].append({"dataset": ds, "arquivo": nome_arq, "erro": mn["erro"]})
        return r
    if ma.get("erro"):
        r["estado"] = "antes_recusado"
        r["categorias"]["arquivo_antes_recusado"] = 1
    pre = pl.read_parquet(Path(novo) / f"{i}.pre.parquet")
    tn = pl.read_parquet(Path(novo) / f"{i}.typed.parquet")
    r["linhas"] = tn.height
    gera = re.search(r"@(\d{8})", item["arquivo"])
    geracao = dt.datetime.strptime(gera[1], "%Y%m%d").date() if gera else None
    contrato_n = _contrato_toml(REPO / "src", ds)
    # 1. datas e idades recalculadas de forma independente (todas as linhas)
    erros, fracoes = _conferir_datas(pre, tn, contrato_n, ds, geracao, tetos, nome_arq)
    r["erros"] += erros + _conferir_idades(pre, tn, ds, nome_arq)
    r["fracoes"] = fracoes
    if ma.get("erro"):
        return r
    # 2. diferenças contra o código antigo, por categoria
    ta = pl.read_parquet(Path(antigo) / f"{i}.typed.parquet")
    if ta.height != tn.height:
        r["erros"].append(
            {
                "dataset": ds,
                "arquivo": nome_arq,
                "coluna": "*",
                "motivo": f"linhas {ta.height} != {tn.height}",
            }  # fmt: skip
        )
        return r
    info = lista["datasets"][ds]
    ren, tipos = info["renomeadas"], info["tipo"]
    datas = {c["nome"]: c for c in contrato_n["coluna"] if c["tipo"] == "date"}
    novas = {c for c in tn.columns} - {ren.get(x, x) for x in ta.columns}
    for col in ta.columns:
        alvo = ren.get(col, col)
        if alvo not in tn.columns:
            if col in info["removidas"] or col.startswith("_"):
                continue
            r["erros"].append(
                {"dataset": ds, "arquivo": nome_arq, "coluna": col, "motivo": "sumiu"}
            )  # fmt: skip
            continue
        a, b = ta[col], tn[alvo]
        if col != alvo:
            r["categorias"]["coluna_renomeada"] = (
                r["categorias"].get("coluna_renomeada", 0) + 1
            )
        iguais = (a.cast(pl.String) == b.cast(pl.String)).fill_null(False) | (
            a.is_null() & b.is_null()
        )
        if iguais.all():
            continue
        fonte = next(
            (
                c["nome_na_fonte"][0].lower()
                for c in contrato_n["coluna"]
                if c["nome"] == alvo
            ),
            None,
        )
        texto = pre[fonte] if fonte in pre.columns else pl.Series([None] * tn.height)
        dif = (
            pl.DataFrame({"a": a, "b": b, "t": texto.cast(pl.String)})
            .filter(~iguais)
            .group_by(["a", "b", "t"])
            .len()
        )
        eh_data = alvo in datas
        for va, vb, vt, n in dif.rows():
            cat = _classificar(col, alvo, va, vb, tipos, eh_data, vt, False)
            if cat is None:
                r["erros"].append(
                    {
                        "dataset": ds,
                        "arquivo": nome_arq,
                        "coluna": col,
                        "novo": alvo,
                        "antigo": repr(va),
                        "valor_novo": repr(vb),
                        "texto": repr(vt),
                    }  # fmt: skip
                )
                break
            r["categorias"][cat] = r["categorias"].get(cat, 0) + n
    r["categorias"]["coluna_nova"] = len(novas)
    return r


def comparar(amostra: list[dict], antigo: Path, novo: Path, lista: dict) -> dict:
    tetos = _tetos()
    tarefas = [
        (i, it, str(antigo), str(novo), lista, tetos) for i, it in enumerate(amostra)
    ]
    with concurrent.futures.ProcessPoolExecutor(max_workers=4) as pool:
        resultados = list(pool.map(_comparar_arquivo, tarefas, chunksize=4))
    estados = collections.Counter(r["estado"] for r in resultados)
    por_dataset: dict[str, dict[str, int]] = collections.defaultdict(
        lambda: collections.defaultdict(int)
    )
    por_categoria: collections.Counter = collections.Counter()
    for r in resultados:
        d = por_dataset[r["dataset"]]
        d["arquivos"] += 1
        d["linhas"] += r["linhas"]
        for k, v in r["categorias"].items():
            d[k] += v
            por_categoria[k] += v
    era = collections.Counter()
    for it in amostra:
        for m in it["motivo"]:
            if m.startswith("era:"):
                era[m] += 1
    maiores = sorted(
        (
            (f, r["dataset"], c)
            for r in resultados
            for c, f in r["fracoes"].items()
            if f > 0.0
        ),
        reverse=True,
    )[:40]
    return {
        "arquivos": dict(estados),
        "eras": dict(era),
        "uf_grande": sum("uf-grande" in it["motivo"] for it in amostra),
        "por_categoria": dict(por_categoria),
        "por_dataset": {k: dict(v) for k, v in sorted(por_dataset.items())},
        "maiores_fracoes_de_nulos": [
            {"dataset": d, "coluna": c, "fracao": round(f, 4)} for f, d, c in maiores
        ],
        "sem_explicacao": [e for r in resultados for e in r["erros"]],
    }


# --------------------------------------------------------------------------------------


def _executar(
    lado: str, amostra_json: Path, saida: Path, base: Path | None, n: int = 4
):
    env = dict(os.environ)
    caminho = [str(base / "src")] if base is not None else []
    caminho.append(str(ANALYTICS_SRC))
    env["PYTHONPATH"] = os.pathsep.join(caminho)
    procs = [
        subprocess.Popen(
            ["nice", "-n", "15", sys.executable, str(Path(__file__)), "converter-fatia",
             "--lado", lado, "--amostra", str(amostra_json), "--saida", str(saida),
             "--fatia", f"{k}/{n}"],
            env=env,
        )
        for k in range(n)
    ]  # fmt: skip
    codigos = [p.wait() for p in procs]
    if any(codigos):
        raise SystemExit(f"conversão do lado {lado} falhou: {codigos}")


def _conferir_lista(antigo_dir: Path) -> dict:
    lista = json.loads(LISTA.read_text())
    if gerar_lista(antigo_dir / "src", REPO / "src") != lista:
        raise SystemExit("paridade_diferencas.json velha: rode gerar-lista")
    return lista


def _relatar(res: dict, saida: Path | None, erros: Path | None = None) -> None:
    resumo = {k: v for k, v in res.items() if k != "sem_explicacao"}
    resumo["sem_explicacao"] = len(res["sem_explicacao"])
    resumo["exemplos_sem_explicacao"] = res["sem_explicacao"][:20]
    texto = json.dumps(resumo, indent=1, ensure_ascii=False, default=str)
    if saida is not None:
        saida.write_text(texto + "\n", encoding="utf-8")
    if erros is not None:
        erros.write_text(
            json.dumps(res["sem_explicacao"], indent=1, ensure_ascii=False, default=str)
        )
    print(texto[:6000])
    if res["sem_explicacao"] or res["arquivos"].get("recusado_novo"):
        raise SystemExit(1)


def main() -> None:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawTextHelpFormatter
    )
    ap.add_argument(
        "passo",
        choices=["preparar", "amostrar", "converter", "converter-fatia", "comparar",
                 "gerar-lista", "tudo"],
    )  # fmt: skip
    ap.add_argument(
        "--raiz", type=Path, help="pasta datasus do bruto (em amostrar e tudo)"
    )
    ap.add_argument("--saida", type=Path)
    ap.add_argument("--amostra", type=Path)
    ap.add_argument("--lado", choices=["antigo", "novo"])
    ap.add_argument("--antigo", type=Path)
    ap.add_argument("--novo", type=Path)
    ap.add_argument("--fatia", default="0/1")
    ap.add_argument("--base", default="origin/main")
    ap.add_argument("--resultado", type=Path)
    ap.add_argument("--erros", type=Path, help="grava a lista completa de diferenças")
    args = ap.parse_args()
    if args.passo in ("amostrar", "tudo"):
        if args.raiz is None:
            ap.error(f"o passo {args.passo} exige --raiz (a pasta datasus do bruto)")
        if not args.raiz.is_dir():
            ap.error(f"--raiz não é uma pasta: {args.raiz}")
    if args.passo == "preparar":
        print(preparar(args.saida, args.base))
    elif args.passo == "amostrar":
        itens = amostrar(args.raiz)
        args.saida.write_text(json.dumps(itens, indent=1))
        print(len(itens), "arquivos")
    elif args.passo == "converter-fatia":
        k, n = map(int, args.fatia.split("/"))
        _converter(args.lado, json.loads(args.amostra.read_text()), args.saida, (k, n))
    elif args.passo == "converter":
        base = args.saida.parent / "antigo" if args.lado == "antigo" else None
        _executar(args.lado, args.amostra, args.saida, base)
    elif args.passo == "gerar-lista":
        lista = gerar_lista(args.antigo / "src", REPO / "src")
        LISTA.write_text(json.dumps(lista, indent=1, ensure_ascii=False) + "\n")
    elif args.passo == "comparar":
        lista = _conferir_lista(args.antigo.parent / "antigo")
        res = comparar(
            json.loads(args.amostra.read_text()), args.antigo, args.novo, lista
        )
        _relatar(res, args.resultado, args.erros)
    else:  # tudo
        trabalho = args.saida
        trabalho.mkdir(parents=True, exist_ok=True)
        preparar(trabalho, args.base)
        amostra = trabalho / "amostra.json"
        amostra.write_text(json.dumps(amostrar(args.raiz), indent=1))
        _executar("antigo", amostra, trabalho / "saida-antigo", trabalho / "antigo")
        _executar("novo", amostra, trabalho / "saida-novo", None)
        lista = _conferir_lista(trabalho / "antigo")
        res = comparar(
            json.loads(amostra.read_text()),
            trabalho / "saida-antigo",
            trabalho / "saida-novo",
            lista,
        )
        (trabalho / "resultado-completo.json").write_text(
            json.dumps(res, indent=1, ensure_ascii=False, default=str)
        )
        _relatar(res, args.resultado, args.erros)


if __name__ == "__main__":
    main()
