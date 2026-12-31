"""Cobertura dos domínios: fração dos registros cujo código tem rótulo, por coluna.

Para cada coluna com ``dominio`` nos contratos, conta os valores no lake e confere o
código (o valor inteiro ou o recorte ``dominio_posicao``/``dominio_tamanho``) contra a
tabela do ``dominio-<sistema>``, como o ``quantilica lake rotular`` faz. O lake é só
lido.

Uso (com o extra ``analysis``)::

    python scripts/cobertura_dominios.py <lake> [--dominios <lake>]
        [--dataset sia-pa ... | --prioritarios] [--contagens <pasta>]
        [--saida cobertura.tsv]

``<lake>`` é a raiz (a que tem ``datasus/<dataset>/``). ``--dominios`` aponta outro
lake para os ``dominio-*``. Com ``--contagens``, a contagem de valores de cada dataset
é gravada lá e reaproveitada na próxima execução (apague o arquivo quando o dataset
mudar).

Colunas da saída: ``preenchidos`` (registros com valor), ``vigente`` (fração com rótulo
na vigência corrente, o padrão do ``rotular``), ``historico`` (em qualquer vigência),
``sem_zeros`` (como ``historico``, sem os valores só de zeros) e ``sem_rotulo`` (os
cinco valores sem rótulo mais frequentes, ``valor:registros``).
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import duckdb
import polars as pl

from datasus_fetcher.lake_contratos import contrato
from datasus_fetcher.meta import datasets as META_DATASETS

#: Datasets prioritários da meta de 99% (plano de saneamento dos domínios).
PRIORITARIOS = (
    "sia-pa",
    "sia-am",
    "sih-rd",
    "sih-sp",
    "sim-do-cid10",
    "sinasc-dn",
    "cnes-st",
)


def colunas_mapeadas(dataset_id: str) -> list:
    """Campos do contrato do dataset que têm ``dominio`` (vazio sem contrato)."""
    try:
        return [c for c in contrato(dataset_id).fields if c.dominio]
    except FileNotFoundError:
        return []


ESQUEMA_CONTAGEM = {"coluna": pl.String, "valor": pl.String, "n": pl.Int64}


def contar(pasta: Path, colunas: list[str], memoria: str) -> pl.DataFrame:
    """``(coluna, valor, n)`` dos valores de cada coluna em todo o dataset."""
    arquivos = sorted(str(p) for p in pasta.rglob("*.parquet"))
    con = duckdb.connect()
    con.execute("SET preserve_insertion_order=false")
    # ``SET`` não aceita parâmetro; o valor entra como literal com as aspas dobradas
    literal = memoria.replace("'", "''")
    con.execute(f"SET memory_limit='{literal}'")
    fonte = f"read_parquet({arquivos!r}, hive_partitioning=true, union_by_name=true)"
    existentes = {r[0] for r in con.execute(f"DESCRIBE FROM {fonte}").fetchall()}
    quadros = [pl.DataFrame(schema=ESQUEMA_CONTAGEM)]
    for coluna in colunas:
        if coluna not in existentes:
            continue
        tabela = con.execute(
            f'SELECT CAST("{coluna}" AS VARCHAR) AS valor, count(*) AS n '
            f"FROM {fonte} GROUP BY ALL"
        ).to_arrow_table()
        quadro = pl.DataFrame(tabela)
        quadro = quadro.select(pl.lit(coluna).alias("coluna"), "valor", "n")
        quadros.append(quadro.cast(ESQUEMA_CONTAGEM))
    return pl.concat(quadros)


def contagens_do_dataset(
    lake: Path,
    dataset_id: str,
    colunas: list[str],
    guardar: Path | None,
    memoria: str,
) -> pl.DataFrame:
    """Contagens do dataset: as guardadas e, para as colunas que faltam, contadas agora.

    O arquivo guardado é lido em fluxo, só nas colunas pedidas: ele pode ter outras
    colunas, grandes, que não cabem na memória.
    """
    arquivo = guardar / f"{dataset_id}.parquet" if guardar else None
    prontas, faltam = None, colunas
    if arquivo and arquivo.is_file():
        guardado = pl.scan_parquet(arquivo)
        tem = guardado.select(pl.col("coluna").unique()).collect(engine="streaming")
        faltam = [c for c in colunas if c not in set(tem["coluna"])]
        prontas = (
            guardado.filter(pl.col("coluna").is_in(colunas))
            .group_by("coluna", "valor")
            .agg(pl.col("n").sum())
            .collect(engine="streaming")
            .cast(ESQUEMA_CONTAGEM)
        )
    if not faltam:
        return prontas
    novas = contar(lake / "datasus" / dataset_id, faltam, memoria)
    if arquivo and novas.height:
        arquivo.parent.mkdir(parents=True, exist_ok=True)
        parcial = arquivo.with_suffix(".parcial")
        partes = [pl.scan_parquet(arquivo)] if prontas is not None else []
        pl.concat([*partes, novas.lazy()], how="diagonal_relaxed").sink_parquet(
            parcial, compression="zstd"
        )
        parcial.replace(arquivo)
    return novas if prontas is None else pl.concat([prontas, novas])


class Dominios:
    """Códigos de cada tabela de domínio do lake: os da vigência corrente e todos."""

    def __init__(self, lake: Path) -> None:
        self._pasta = lake / "datasus"
        self._datasets: dict[str, pl.DataFrame] = {}

    def codigos(self, dominio: str) -> tuple[set[str], set[str]] | None:
        dataset, _, tabela = dominio.partition("/")
        if dataset not in self._datasets:
            arquivos = sorted((self._pasta / dataset).rglob("*.parquet"))
            if not arquivos:
                return None
            self._datasets[dataset] = pl.concat(
                pl.read_parquet(a, columns=["tabela", "codigo", "data_fim_vigencia"])
                for a in arquivos
            )
        linhas = self._datasets[dataset].filter(
            (pl.col("tabela") == tabela) & pl.col("codigo").is_not_null()
        )
        if linhas.is_empty():
            return None
        fim = pl.col("data_fim_vigencia")
        correntes = linhas.filter(fim.is_null())
        if correntes.is_empty():
            correntes = linhas.filter(fim == fim.max())
        limpo = pl.col("codigo").str.strip_chars()
        return (
            set(correntes.select(limpo)["codigo"]),
            set(linhas.select(limpo)["codigo"]),
        )


def medir(campo, contagem: pl.DataFrame, codigos: tuple[set[str], set[str]]) -> dict:
    """Cobertura de uma coluna a partir das contagens ``(valor, n)``."""
    correntes, todos = codigos
    valores = contagem.with_columns(pl.col("valor").str.strip_chars()).filter(
        pl.col("valor").is_not_null() & (pl.col("valor") != "")
    )
    codigo = pl.col("valor")
    if campo.dominio_posicao or campo.dominio_tamanho:
        tamanho = campo.dominio_tamanho or max(map(len, todos))
        inicio = (campo.dominio_posicao or 1) - 1
        codigo = codigo.str.slice(inicio, tamanho).str.strip_chars()
    valores = valores.with_columns(
        codigo.is_in(list(correntes)).alias("vigente"),
        codigo.is_in(list(todos)).alias("historico"),
    )
    total = int(valores["n"].sum() or 0)
    melhor = "historico"

    def fracao(quadro: pl.DataFrame, coluna: str) -> float | None:
        soma = int(quadro["n"].sum() or 0)
        if not soma:
            return None
        return int(quadro.filter(pl.col(coluna))["n"].sum() or 0) / soma

    sem_zeros = valores.filter(~pl.col("valor").str.contains(r"^0+$"))
    falta = (
        valores.filter(~pl.col(melhor))
        .group_by("valor")
        .agg(pl.col("n").sum())
        .sort(["n", "valor"], descending=[True, False])
        .head(5)
    )
    return {
        "preenchidos": total,
        "vigente": fracao(valores, "vigente"),
        "historico": fracao(valores, "historico"),
        "sem_zeros": fracao(sem_zeros, melhor),
        "sem_rotulo": " ".join(
            f"{re.sub(r'[^ -~]', '?', v)}:{n}" for v, n in falta.iter_rows()
        ),
    }


def cobertura(
    lake: Path,
    dominios: Path,
    ids: list[str],
    guardar: Path | None,
    memoria: str = "16GB",
) -> list[dict]:
    """Uma linha por (dataset, coluna com ``dominio``) presente no lake."""
    tabelas = Dominios(dominios)
    saida: list[dict] = []
    for dataset_id in ids:
        campos = colunas_mapeadas(dataset_id)
        if not campos or not (lake / "datasus" / dataset_id).is_dir():
            continue
        print(dataset_id, file=sys.stderr, flush=True)
        nomes = [c.name for c in campos]
        contagens = contagens_do_dataset(lake, dataset_id, nomes, guardar, memoria)
        for campo in campos:
            codigos = tabelas.codigos(campo.dominio)
            linha = {
                "dataset": dataset_id,
                "coluna": campo.name,
                "dominio": campo.dominio,
            }
            if codigos is None:
                saida.append(linha | {"sem_rotulo": "tabela ausente no lake"})
                continue
            contagem = contagens.filter(pl.col("coluna") == campo.name)
            saida.append(linha | medir(campo, contagem, codigos))
    return saida


COLUNAS = (
    "dataset",
    "coluna",
    "dominio",
    "preenchidos",
    "vigente",
    "historico",
    "sem_zeros",
    "sem_rotulo",
)


def _texto(valor: object) -> str:
    if valor is None:
        return ""
    return f"{valor:.4f}" if isinstance(valor, float) else str(valor)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("lake", type=Path)
    ap.add_argument("--dominios", type=Path, help="lake dos dominio-*")
    ap.add_argument("--dataset", action="append", help="padrão: todos")
    ap.add_argument("--prioritarios", action="store_true", help="os sete da meta")
    ap.add_argument("--contagens", type=Path, help="guarda e reaproveita as contagens")
    ap.add_argument("--saida", type=Path, help="TSV (padrão: a tela)")
    ap.add_argument("--memoria", default="16GB", help="teto da contagem no DuckDB")
    args = ap.parse_args(argv)

    ids = args.dataset or list(PRIORITARIOS if args.prioritarios else META_DATASETS)
    dominios = args.dominios or args.lake
    linhas = cobertura(args.lake, dominios, sorted(ids), args.contagens, args.memoria)
    texto = "\n".join(
        ["\t".join(COLUNAS)]
        + ["\t".join(_texto(x.get(c)) for c in COLUNAS).rstrip("\t") for x in linhas]
    )
    if args.saida:
        args.saida.write_text(texto + "\n", "utf-8")
    else:
        print(texto)
    return 0


if __name__ == "__main__":
    sys.exit(main())
