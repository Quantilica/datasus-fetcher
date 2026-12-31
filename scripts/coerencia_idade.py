"""Coerência da idade derivada com o próprio dado, num lake já convertido.

A paridade (``paridade_conversao.py``) recalcula a idade pela mesma regra do leitor: se
a regra lê errado a fonte, as duas erram juntas. Aqui a referência é outra:

- a idade é comparada com ``data_nascimento`` e a data do evento;
- a quantidade em dias ou meses não pode ser sempre zero se as datas dizem que não é;
- os nascimentos depois do evento são contados;
- no ``sia-pa``, sem nascimento, a fração de idade zero de cada mês é comparada com a
  mediana dos vizinhos (seis meses antes, dezoito depois).

Só lê. Uso::

    uv run --with duckdb python scripts/coerencia_idade.py LAKE/datasus [dataset ...]

Sai com 1 se algum dataset e ano passar dos limites abaixo.
"""

from __future__ import annotations

import statistics
import sys
from pathlib import Path

import duckdb

#: Data do evento de cada dataset com nascimento. No SIH é a internação, não a saída: a
#: AIH de longa permanência guarda a idade na entrada (1992 e 1993 têm só a saída).
EVENTO = {
    "cih-cr": "data_internacao",
    "ciha": "data_atendimento",
    "sia-ps": "data_inicio_atendimento",
    "sia-sad": "data_inicio_atendimento",
    "sih-rd": "coalesce(data_internacao, data_saida)",
    "sih-rj": "data_internacao",
    "sim-do-cid10": "data_obito",
}
#: Fração máxima de linhas com idade a mais de um ano da calculada.
LIMITE_IDADE = 0.01
#: A mesma fração entre as linhas de 100 anos ou mais, que o total esconde.
LIMITE_CENTENARIOS = 0.30
#: Fração máxima de quantidades zero, em dias ou meses, com idade real maior que zero.
LIMITE_QUANTIDADE = 0.50
#: Fração máxima de nascimentos depois do evento.
LIMITE_FUTURO = 0.001
#: Quantas vezes a mediana dos meses vizinhos a fração de idade zero pode valer.
SALTO_ZEROS = 3.0
#: Grupos menores que isto não reprovam.
MINIMO = 100


def _fonte(raiz: Path, dataset: str) -> str:
    return (
        f"read_parquet('{raiz}/{dataset}/**/*.parquet', "
        "hive_partitioning = true, union_by_name = true)"
    )


def _fracao(parte: int, todo: int) -> float:
    return parte / todo if todo >= MINIMO else 0.0


def conferir_datas(con: duckdb.DuckDBPyConnection, raiz: Path, ds: str) -> list[str]:
    evento = EVENTO[ds]
    linhas = con.execute(
        f"""
        with t as (
            select ano, idade_anos a, idade_unidade u, idade_quantidade q,
                data_nascimento n, {evento} e,
                date_sub('year', data_nascimento, {evento}) r
            from {_fonte(raiz, ds)}
            where data_nascimento is not null and {evento} is not null
        )
        select ano, count(*), count(*) filter (n > e),
            count(a), count(*) filter (abs(a - r) > 1),
            count(*) filter (a >= 100),
            count(*) filter (a >= 100 and abs(a - r) > 1),
            count(q) filter (u in ('dias', 'meses') and n < e - interval 1 month),
            count(*) filter (
                u in ('dias', 'meses') and n < e - interval 1 month and q = 0
            )
        from t group by ano order by ano
        """
    ).fetchall()
    erros = []
    for ano, total, futuro, com, fora, cem, cem_fora, qtd, qtd_zero in linhas:
        medidas = (
            ("nascimento depois do evento", futuro, total, LIMITE_FUTURO),
            ("idade longe das datas", fora, com, LIMITE_IDADE),
            ("100 anos ou mais longe das datas", cem_fora, cem, LIMITE_CENTENARIOS),
            ("quantidade zero indevida", qtd_zero, qtd, LIMITE_QUANTIDADE),
        )
        for nome, parte, todo, limite in medidas:
            if (f := _fracao(parte, todo)) > limite:
                erros.append(f"{ds} {ano}: {nome}: {parte:,} de {todo:,} ({f:.2%})")
    return erros


def conferir_zeros(con: duckdb.DuckDBPyConnection, raiz: Path) -> list[str]:
    linhas = con.execute(
        f"""
        select ano, mes, count(idade_anos), count(*) filter (idade_anos = 0)
        from {_fonte(raiz, "sia-pa")} where ano >= 2008
        group by ano, mes having count(idade_anos) > 0 order by ano, mes
        """
    ).fetchall()
    fracoes = [z / n for _, _, n, z in linhas]
    erros = []
    for i, (ano, mes, n, z) in enumerate(linhas):
        # Mais meses depois que antes: um trecho longo com defeito não é a referência.
        vizinhos = fracoes[max(0, i - 6) : i] + fracoes[i + 1 : i + 19]
        if vizinhos and fracoes[i] > SALTO_ZEROS * statistics.median(vizinhos):
            erros.append(
                f"sia-pa {ano}-{mes}: idade zero em {z:,} de {n:,} ({z / n:.2%})"
            )
    return erros


def main() -> int:
    raiz = Path(sys.argv[1])
    pedidos = sys.argv[2:] or [*EVENTO, "sia-pa"]
    con = duckdb.connect()
    con.execute("set memory_limit = '12GB'")
    erros = []
    for ds in pedidos:
        novos = conferir_zeros(con, raiz) if ds == "sia-pa" else []
        if ds in EVENTO:
            novos = conferir_datas(con, raiz, ds)
        print(f"{ds}: {len(novos)} fora do limite", flush=True)
        erros += novos
    print(*erros, sep="\n")
    return 1 if erros else 0


if __name__ == "__main__":
    raise SystemExit(main())
