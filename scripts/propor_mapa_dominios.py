"""Propõe o mapa coluna → tabela de domínio (``dominio``) dos contratos (Fase 2.3).

Cruza o ``nome_na_fonte`` de cada coluna dos contratos com os campos dos ``.def`` do
TabWin e imprime a sugestão em TSV, para revisão humana. NÃO altera nenhum contrato.

Uso (``uv run`` no worktree, com o extra ``analysis``)::

    python scripts/propor_mapa_dominios.py <pasta _auxiliar> [--dataset sia-pa ...]
        [--formato tsv|diff] [--divergencias]

``<pasta _auxiliar>`` tem a forma do bruto: ``<sistema>/<pacote>.zip`` (por exemplo,
``/mnt/dados/quantilica-executor/aux-datasus`` com ``<sistema>/zips/*.zip``: passe a
pasta que contém as pastas de sistema; ``zips/`` é descido sozinho). Só os pacotes
vigentes (fim nulo) de cada sistema entram. Os ``.def`` são lidos dos ZIPs, sem
extrair nada para o disco.

O prefixo do dataset diz o sistema (``sia-pa`` → ``sia``). Sem ``.def`` que cubra o
contrato, o dataset sai com zero colunas.
"""

from __future__ import annotations

import argparse
import sys
import zipfile
from collections import Counter
from pathlib import Path

from datasus_fetcher import lake_dominios as ld
from datasus_fetcher.lake_contratos import contrato
from datasus_fetcher.meta import datasets as META_DATASETS

PREFIXO_SISTEMA = {
    "sia": "sia",
    "sih": "sih",
    "sim": "sim",
    "sinasc": "sinasc",
    "cnes": "cnes",
    "ciha": "ciha",
    "cih": "cih",
    "cmd": "cmd",
    "pce": "pce",
    "po": "po",
    "resp": "resp",
    "sinan": "sinan",
    "siscolo": "siscolo",
    "sismama": "sismama",
    "sisprenatal": "sisprenatal",
}


def sistema_do_dataset(dataset_id: str) -> str | None:
    """``sia-pa`` → ``sia``; ``None`` se o prefixo não é um sistema com ``.def``."""
    return PREFIXO_SISTEMA.get(dataset_id.split("-", 1)[0])


def zips_vigentes(raiz: Path, sistema: str) -> list[Path]:
    """ZIPs dos pacotes vigentes do sistema (sem carimbo repetido)."""
    pasta = raiz / sistema
    pasta = pasta / "zips" if (pasta / "zips").is_dir() else pasta
    achados = []
    for z in sorted(pasta.glob("*.zip")):
        nome = ld._STAMP.sub("", z.stem).lower()
        pacote = ld.pacotes().get((sistema, nome))
        if pacote is not None and pacote.vigente:
            achados.append(z)
    return achados


def ler_campos(zips: list[Path]) -> list[ld.DefCampo]:
    """Linhas dos ``.def`` de cada ZIP (lidos em memória)."""
    campos: list[ld.DefCampo] = []
    for z in zips:
        with zipfile.ZipFile(z) as zf:
            for info in zf.infolist():
                if info.filename.lower().endswith(".def"):
                    campos.extend(ld.ler_def(zf.read(info), Path(info.filename).name))
    return campos


def tipos_do_pacote(zips: list[Path]) -> dict[str, str]:
    """``tipo_tabela`` das tabelas citadas (lidas dos ``.cnv`` dos pacotes)."""
    tipos: dict[str, str] = {}
    for z in zips:
        tabelas, _ = ld.ler_pacote(z)
        tipos.update({t.tabela: t.tipo_tabela for t in tabelas})
    return tipos


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("auxiliar", type=Path)
    ap.add_argument("--dataset", action="append", help="só estes datasets")
    ap.add_argument("--formato", choices=["tsv", "diff"], default="tsv")
    ap.add_argument("--divergencias", action="store_true", help="lista contrato × .def")
    args = ap.parse_args(argv)

    cache: dict[str, tuple[list[ld.DefCampo], dict[str, str]]] = {}
    contagem: Counter[str] = Counter()
    total: Counter[str] = Counter()
    if args.formato == "tsv" and not args.divergencias:
        cols = "dataset coluna nome_na_fonte def dominio tipo_tabela posicao"
        print("\t".join([*cols.split(), "dominios_agrupamento", "outras_tabelas"]))
    for dataset_id in sorted(args.dataset or META_DATASETS):
        sistema = sistema_do_dataset(dataset_id)
        try:
            ct = contrato(dataset_id)
        except FileNotFoundError:
            continue
        if sistema is None:
            continue
        total[dataset_id] = len(ct.fields)
        if sistema not in cache:
            zips = zips_vigentes(args.auxiliar, sistema)
            cache[sistema] = (
                ler_campos(zips),
                tipos_do_pacote(zips) if not args.divergencias else {},
            )
        campos, tipos = cache[sistema]
        if args.divergencias:
            for linha in ld.divergencias_def(dataset_id, ct, campos):
                print(linha)
            continue
        for p in ld.propor_mapa(dataset_id, ct, campos, sistema, tipos):
            contagem[dataset_id] += 1
            if args.formato == "tsv":
                print(
                    "\t".join(
                        [
                            p.dataset,
                            p.coluna,
                            p.nome_na_fonte,
                            p.def_arquivo,
                            p.dominio,
                            p.tipo_tabela,
                            "" if p.posicao is None else str(p.posicao),
                            ",".join(p.agrupamentos),
                            str(p.outras),
                        ]
                    )
                )
            else:
                print(f"--- contratos/{dataset_id}.columns.toml  [{p.coluna}]")
                print(f'+dominio = "{p.dominio}"')
                if p.posicao not in (None, 1):
                    print(f"+dominio_posicao = {p.posicao}")
                if p.agrupamentos:
                    lista = ", ".join(f'"{a}"' for a in p.agrupamentos)
                    print(f"+dominios_agrupamento = [{lista}]")
    if not args.divergencias:
        print("# colunas mapeadas por dataset (mapeadas/colunas):", file=sys.stderr)
        for dataset_id in sorted(total):
            print(
                f"#   {dataset_id}\t{contagem[dataset_id]}/{total[dataset_id]}",
                file=sys.stderr,
            )
    return 0


if __name__ == "__main__":
    sys.exit(main())
