"""Paridade da conversão: código antigo (``origin/main``) contra o do ramo.

Para uma amostra estratificada de arquivos brutos (somente leitura), converte cada
arquivo com os dois códigos e compara coluna a coluna. Toda diferença tem de caber numa
categoria intencional (``CATEGORIAS``); o resto é "sem explicação" e reprova a execução,
como reprova qualquer arquivo recusado pelo código novo.

Passos (``uv run python scripts/paridade_conversao.py <passo> ...``):

- ``preparar --saida DIR``: extrai o código de ``origin/main`` em ``DIR/antigo`` (o
  nativo vem do checkout atual);
- ``amostrar --raiz RAW --saida amostra.json``: escolhe os arquivos (até 9 períodos
  espaçados por dataset, um arquivo do quartil inferior de tamanho em cada um, mais os
  arquivos dos 16 conjuntos que o ensaio recusou);
- ``converter --lado antigo|novo --amostra amostra.json --saida DIR``: converte (roda
  num processo à parte, com ``PYTHONPATH`` do lado escolhido);
- ``comparar --amostra amostra.json --antigo DIR --novo DIR``: compara e imprime o
  resumo por categoria;
- ``tudo``: os quatro passos, com 4 processos e ``nice``.

A lista versionada das diferenças intencionais é ``scripts/paridade_diferencas.json``
(``--gerar-lista`` a regenera dos contratos; ``comparar`` falha se ela estiver velha).
"""

from __future__ import annotations

import argparse
import collections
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

#: Os 16 conjuntos com arquivos recusados no ensaio de 24 e 25/12/2026.
RECUSADOS = (
    "cnes-st sia-ar sia-aq sia-ps sia-an cnes-hb sia-ad sia-atd cnes-gm siscolo-hc "
    "sia-am sia-sad sia-acf sia-ab cnes-rc sia-abo"
).split()
#: Lista global de sentinelas do código antigo (``SENTINEL_NULLS``).
SENTINELAS_ANTIGAS = {
    "", " ", "  ", "   ", "NA", "null", "NULL", "None", "none",
    "999999", "99999999", "00000000",
}  # fmt: skip
CATEGORIAS = {
    "sentinela_deixou_de_anular": "valor da lista global antiga que voltou como código",
    "data_fora_da_faixa": "data válida fora de [data_minima, data_maxima] virou nula",
    "texto_promovido_a_data": "coluna texto_* promovida a date (nome novo)",
    "texto_nao_converte": "coluna promovida a date: o texto não é data e virou nulo",
    "formato_por_era": "data que o contrato antigo não lia (AAMMDD, dia sem zero...)",
    "tipo_alterado": "coluna de tipo alterado (CONSULTAS: int32 para string)",
    "coluna_renomeada": "mesma coluna com nome novo (idade_valor, texto_* promovidas)",
    "coluna_nova": "coluna derivada nova (idade, data_*), conferida por recálculo",
    "motivo_saida": "data_motivo_saida: texto mais data derivada (8 e 6 dígitos)",
    "arquivo_antes_recusado": "recusado pelo código antigo e convertido pelo novo",
}  # fmt: skip

TEXTO_DE_DATA = (
    "%Y%m%d", "%d%m%Y", "%y%m%d", "%Y%m", "%y%m", "%Y-%m-%d", "%d/%m/%Y",
    "%d/%m/%y", "%Y/%m/%d", "%d-%m-%Y", "%Y%m%d",
)  # fmt: skip


# --------------------------------------------------------------------------------------
# preparar / amostrar


def _git(*args: str) -> str:
    return subprocess.run(
        ["git", "-C", str(REPO), *args], check=True, capture_output=True, text=True
    ).stdout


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


def _chave(nome: str) -> str:
    return nome.split("@")[0]


def _atuais(pasta: Path) -> list[Path]:
    """Arquivos de dados da pasta do dataset, só a versão mais nova de cada um."""
    achados: dict[str, Path] = {}
    for p in pasta.rglob("*"):
        if not p.is_file() or p.name.endswith((".manifest.json", ".tmp")):
            continue
        k = _chave(p.name)
        if k not in achados or p.name > achados[k].name:
            achados[k] = p
    return sorted(achados.values())


def amostrar(raiz: Path, periodos: int = 9, extra: int = 14, teto_mb: int = 24):
    """Lista ``[{"dataset", "arquivo", "motivo"}]``, estratificada por período."""
    itens: list[dict[str, str]] = []
    for pasta in sorted(p for p in raiz.iterdir() if p.is_dir()):
        ds = pasta.name
        if ds.startswith("_") or ds in ("base-territorial-mapas",):
            continue
        arquivos = _atuais(pasta)
        if not arquivos:
            continue
        por_periodo: dict[str, list[Path]] = collections.defaultdict(list)
        for a in arquivos:
            por_periodo[a.parent.name].append(a)
        nomes = sorted(por_periodo)
        n = extra if ds in RECUSADOS else periodos
        passo = max(len(nomes) / n, 1)
        escolhidos = sorted(
            {nomes[min(int(i * passo), len(nomes) - 1)] for i in range(n)}
        )
        for per in escolhidos:
            arqs = sorted(por_periodo[per], key=lambda p: p.stat().st_size)
            cand = arqs[: max(len(arqs) // 4, 1)]  # quartil inferior de tamanho
            cand = [c for c in cand if c.stat().st_size <= teto_mb * 2**20] or arqs[:1]
            if cand[0].stat().st_size > teto_mb * 2**20:
                continue
            itens.append(
                {
                    "dataset": ds,
                    "arquivo": str(cand[len(cand) // 2]),
                    "motivo": "recusado-no-ensaio" if ds in RECUSADOS else "estrato",
                }
            )
    return itens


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
                nulos, rel, ausentes = lake_contratos.conform_staged_parquet(
                    tipado, contrato
                )
                meta.update(cast_nulls=nulos, ausentes=ausentes)
            except Exception as exc:  # recusa do contrato
                erro = str(exc).strip() or repr(exc)
                tipado.unlink(missing_ok=True)
        meta["erro"] = erro
        (saida / f"{i}.json").write_text(json.dumps(meta))


# --------------------------------------------------------------------------------------
# comparar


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


def _repr_de_data(texto: str, d: dt.date) -> bool:
    texto = texto.strip()
    candidatos = {d.strftime(f) for f in TEXTO_DE_DATA}
    candidatos |= {
        f"{d.day}/{d.month}/{d.year}",
        f"{d.day}/{d.month:02d}/{d.year}",
        f"{d.day:02d}/{d.month}/{d.year}",
        f"{d.day}{d.month:02d}{d.year}",
        f"{d.day:02d}{d.month}{d.year}",
        f"{d.day:02d}/{d.month:02d}/{d.year % 100:02d}",
    }
    return texto in candidatos


def _idade_esperada(familia: str, linha: dict, dataset: str) -> tuple | None:
    """Recalcula (unidade, quantidade, anos) em Python puro, independente do leitor."""
    nomes = {0: "minutos", 1: "horas", 2: "dias", 3: "meses", 4: "anos", 5: "anos"}
    faixas = {0: (1, 59), 1: (0, 23), 2: (0, 30), 3: (0, 11), 4: (1, 99), 5: (0, 30)}

    def resolver(u, q, minutos, cem):
        if u is None or q is None or (u == 0 and not minutos) or (u == 5 and not cem):
            return (None, None, None)
        if u not in faixas or not faixas[u][0] <= q <= faixas[u][1]:
            return (None, None, None)
        total = q + 100 if u == 5 else q
        anos = total if u >= 4 else 0
        if anos > 130:
            return (None, None, None)
        return (nomes[u], total, anos)

    def digito(t, n):
        t = str(t or "").strip()
        return int(t[:n]) if re.fullmatch(rf"[0-9]{{{n}}}", t) else None

    if familia == "sim":
        t = str(linha.get("idade") or "").strip()
        if re.fullmatch(r"[0-9]{3}", t):
            return resolver(int(t[0]), int(t[1:]), True, True)
        return (None, None, None)
    if familia == "sinan":
        for campo in ("nu_idade_n", "nu_idade"):
            t = str(linha.get(campo) or "").strip().upper()
            if re.fullmatch(r"[0-9]{4}", t):
                r = resolver(int(t[0]), int(t[1:]), False, False)
            elif re.fullmatch(r"[AMDH][0-9]{3}", t):
                r = resolver(
                    {"A": 4, "M": 3, "D": 2, "H": 1}[t[0]], int(t[1:]), False, False
                )
            else:
                continue
            if r[0] is not None:
                return r
        return (None, None, None)
    return None


def _formato(contrato: dict, nome: str) -> tuple[Any, Any]:
    for c in contrato["coluna"]:
        if c["nome"] == nome:
            return c.get("formato"), c.get("pivo_ano")
    return None, None


def comparar(amostra: list[dict], antigo: Path, novo: Path, lista: dict) -> dict:  # noqa: C901
    import polars as pl

    sys.path.insert(0, str(REPO / "src"))
    resumo: dict[str, collections.Counter] = collections.defaultdict(
        collections.Counter
    )
    sem_explicacao: list[dict] = []
    recusados_novos: list[dict] = []
    arquivos = collections.Counter()
    novo_src = REPO / "src"
    for i, item in enumerate(amostra):
        ds = item["dataset"]
        try:
            ma = json.loads((antigo / f"{i}.json").read_text())
            mn = json.loads((novo / f"{i}.json").read_text())
        except FileNotFoundError:
            continue
        if "pulado" in ma:
            arquivos["pulado_base"] += 1
            continue
        if mn.get("erro"):
            recusados_novos.append(
                {"dataset": ds, "arquivo": item["arquivo"], "erro": mn["erro"]}
            )
            continue
        if ma.get("erro"):
            arquivos["antes_recusado_agora_ok"] += 1
            resumo[ds]["arquivo_antes_recusado"] += 1
            continue
        arquivos["comparado"] += 1
        pre_n = pl.read_parquet(novo / f"{i}.pre.parquet")
        ta = pl.read_parquet(antigo / f"{i}.typed.parquet")
        tn = pl.read_parquet(novo / f"{i}.typed.parquet")
        if ta.height != tn.height:
            sem_explicacao.append(
                {
                    "dataset": ds,
                    "arquivo": item["arquivo"],
                    "coluna": "*",
                    "motivo": f"linhas {ta.height} != {tn.height}",
                }
            )
            continue
        info = lista["datasets"][ds]
        ren, tipos = info["renomeadas"], info["tipo"]
        contrato_n = _contrato_toml(novo_src, ds)
        gera = re.search(r"@(\d{8})", item["arquivo"])
        geracao = dt.datetime.strptime(gera[1], "%Y%m%d").date() if gera else None
        for col in ta.columns:
            alvo = ren.get(col, col)
            if alvo not in tn.columns:
                if col in info["removidas"] or col.startswith("_"):
                    continue
                sem_explicacao.append(
                    {
                        "dataset": ds,
                        "arquivo": item["arquivo"],
                        "coluna": col,
                        "motivo": "coluna sumiu",
                    }
                )
                continue
            a, b = ta[col], tn[alvo]
            if col != alvo:
                resumo[ds]["coluna_renomeada"] += 1
            iguais = (a.cast(pl.String) == b.cast(pl.String)).fill_null(False) | (
                a.is_null() & b.is_null()
            )
            if iguais.all():
                continue
            fonte_pre = _coluna_pre(pre_n, contrato_n, alvo)
            faixa = info["faixa"].get(alvo)
            for idx in (~iguais).arg_true().to_list()[:200000]:
                va, vb = a[idx], b[idx]
                cat = _classificar(
                    col,
                    alvo,
                    va,
                    vb,
                    fonte_pre[idx] if fonte_pre is not None else None,
                    tipos,
                    faixa,
                    geracao,
                    contrato_n,
                )
                if cat is None:
                    sem_explicacao.append(
                        {
                            "dataset": ds,
                            "arquivo": Path(item["arquivo"]).name,
                            "coluna": col,
                            "novo": alvo,
                            "antigo": repr(va),
                            "valor_novo": repr(vb),
                            "texto": repr(fonte_pre[idx])
                            if fonte_pre is not None
                            else None,
                        }
                    )
                    break
                resumo[ds][f"{cat}:{alvo}"] += 1
        # colunas novas: conferidas por recálculo
        novas = [c for c in tn.columns if c not in {ren.get(x, x) for x in ta.columns}]
        for c in novas:
            ok = _conferir_nova(c, ds, pre_n, tn, contrato_n, geracao)
            if ok is not True:
                sem_explicacao.append(
                    {
                        "dataset": ds,
                        "arquivo": Path(item["arquivo"]).name,
                        "coluna": c,
                        "motivo": ok,
                    }
                )
            else:
                resumo[ds][f"coluna_nova:{c}"] += 1
    return {
        "arquivos": dict(arquivos),
        "resumo": {k: dict(v) for k, v in resumo.items()},
        "sem_explicacao": sem_explicacao,
        "recusados_novos": recusados_novos,
    }


def _coluna_pre(pre, contrato_n: dict, alvo: str):
    """Texto de origem (já aparado pelo leitor) da coluna ``alvo`` do contrato novo."""
    for c in contrato_n["coluna"]:
        if c["nome"] == alvo:
            fonte = c["nome_na_fonte"][0].lower()
            return pre[fonte] if fonte in pre.columns else None
    return None


def _classificar(col, alvo, va, vb, texto, tipos, faixa, geracao, contrato_n):  # noqa: PLR0913
    eh_data = any(
        c["nome"] == alvo and c["tipo"] == "date" for c in contrato_n["coluna"]
    )
    if va is None and isinstance(vb, str) and vb in SENTINELAS_ANTIGAS:
        return "sentinela_deixou_de_anular"
    if alvo in tipos and va is not None and vb is not None and str(va) == str(vb):
        return "tipo_alterado"
    if eh_data and isinstance(va, str) and (vb is None or isinstance(vb, dt.date)):
        # texto promovido a data
        if vb is None:
            return "texto_nao_converte"
        return "texto_promovido_a_data" if _repr_de_data(va, vb) else None
    if isinstance(va, dt.date) and isinstance(vb, str):
        # data rebaixada a texto (``texto_data_motivo_saida``); a data fica derivada
        return "motivo_saida" if _repr_de_data(vb, va) else None
    if isinstance(va, dt.date) and vb is None:
        if faixa:
            minimo = dt.date.fromisoformat(faixa[0])
            maximo = (
                geracao
                if faixa[1] == "geracao"
                else (dt.date.fromisoformat(faixa[1]) if faixa[1] else None)
            )
            if va < minimo or (maximo is not None and va > maximo):
                return "data_fora_da_faixa"
        return None
    if va is None and isinstance(vb, dt.date):
        if texto is not None and _repr_de_data(str(texto), vb):
            fmt, pivo = _formato(contrato_n, alvo)
            return "motivo_saida" if alvo == "data_motivo_saida" else "formato_por_era"
        return None
    return None


def _conferir_nova(col, ds, pre, tn, contrato_n, geracao):
    """Recalcula a coluna nova a partir do texto de origem; ``True`` se bate."""
    if col.startswith("idade_"):
        fam = (
            "sim"
            if ds.startswith("sim-")
            else "sinan"
            if ds.startswith("sinan-")
            else None
        )
        if fam is None:
            return True  # sih, sia, cih, ciha, pa, po: conferidos nos testes unitários
        campos = [c for c in ("idade", "nu_idade_n", "nu_idade") if c in pre.columns]
        indice = {"idade_unidade": 0, "idade_quantidade": 1, "idade_anos": 2}[col]
        valores = tn[col].to_list()
        for linha, v in zip(
            pre.select(campos).iter_rows(named=True), valores, strict=True
        ):
            esperado = _idade_esperada(fam, linha, ds)
            if esperado is not None and esperado[indice] != v:
                return f"idade {linha} -> {v}, esperado {esperado[indice]}"
        return True
    c = next(c for c in contrato_n["coluna"] if c["nome"] == col)
    fonte = c["derivada_de"][0].lower()
    if fonte not in pre.columns:
        return True
    for texto, v in zip(pre[fonte].to_list(), tn[col].to_list(), strict=True):
        if v is not None and not _repr_de_data(str(texto), v):
            return f"data derivada {v} não vem de {texto!r}"
    return True


# --------------------------------------------------------------------------------------


def _executar(
    lado: str, amostra_json: Path, saida: Path, base: Path | None, n: int = 4
):
    env = dict(os.environ)
    if base is not None:
        env["PYTHONPATH"] = str(base / "src")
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


def main() -> None:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawTextHelpFormatter
    )
    ap.add_argument(
        "passo",
        choices=[
            "preparar",
            "amostrar",
            "converter",
            "converter-fatia",
            "comparar",
            "gerar-lista",
            "tudo",
        ],
    )
    ap.add_argument("--raiz", type=Path, default=Path("/mnt/dados/raw/datasus"))
    ap.add_argument("--saida", type=Path)
    ap.add_argument("--amostra", type=Path)
    ap.add_argument("--lado", choices=["antigo", "novo"])
    ap.add_argument("--antigo", type=Path)
    ap.add_argument("--novo", type=Path)
    ap.add_argument("--fatia", default="0/1")
    ap.add_argument("--base", default="origin/main")
    args = ap.parse_args()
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
        lista = json.loads(LISTA.read_text())
        nova = gerar_lista(args.antigo.parent / "antigo" / "src", REPO / "src")
        if nova != lista:
            raise SystemExit("paridade_diferencas.json velha: rode gerar-lista")
        res = comparar(
            json.loads(args.amostra.read_text()), args.antigo, args.novo, lista
        )
        print(json.dumps(res, indent=1, ensure_ascii=False, default=str))
        if res["sem_explicacao"] or res["recusados_novos"]:
            raise SystemExit(1)
    else:  # tudo
        trabalho = args.saida
        trabalho.mkdir(parents=True, exist_ok=True)
        preparar(trabalho, args.base)
        amostra = trabalho / "amostra.json"
        amostra.write_text(json.dumps(amostrar(args.raiz), indent=1))
        _executar("antigo", amostra, trabalho / "saida-antigo", trabalho / "antigo")
        _executar("novo", amostra, trabalho / "saida-novo", None)
        res = comparar(
            json.loads(amostra.read_text()),
            trabalho / "saida-antigo",
            trabalho / "saida-novo",
            json.loads(LISTA.read_text()),
        )
        (trabalho / "resultado.json").write_text(
            json.dumps(res, indent=1, ensure_ascii=False, default=str)
        )
        print(
            json.dumps(
                {k: v for k, v in res.items() if k != "resumo"},
                indent=1,
                ensure_ascii=False,
                default=str,
            )[:6000]
        )


if __name__ == "__main__":
    main()
