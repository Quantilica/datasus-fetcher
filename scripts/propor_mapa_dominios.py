"""Propõe o mapa coluna → tabela de domínio (``dominio``) dos contratos (Fase 2.3).

Cruza o ``nome_na_fonte`` de cada coluna dos contratos com os campos dos ``.def`` do
TabWin e imprime a sugestão em TSV, para revisão humana. NÃO altera nenhum contrato.

Uso (``uv run`` no worktree, com o extra ``analysis``)::

    python scripts/propor_mapa_dominios.py <pasta _auxiliar> [--dataset sia-pa ...]
        [--formato tsv|diff|campos] [--divergencias] [--externos ARQ]

``<pasta _auxiliar>`` tem a forma do bruto: ``<sistema>/<pacote>.zip``. Vale também
``<sistema>/zips/*.zip``: passe a pasta que contém as pastas de sistema, e ``zips/`` é
descido sozinho. Os ``.def`` são lidos dos ZIPs, sem extrair nada para o disco; os
de cada dataset, por prioridade, estão em ``dominios/defs.toml``.

``--formato campos`` imprime o recorte dos ``.def`` que os contratos usam, uma linha por
(dataset, campo, ``.def``) com as tabelas. É o retrato versionado em
``tests/fixtures/dominios/def_campos.tsv``, contra o qual o teste confere as chaves
``dominio`` sem precisar dos pacotes.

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


def zips_dos_pacotes(raiz: Path, sistema: str) -> list[Path]:
    """ZIPs dos pacotes conhecidos do sistema, o mais novo de cada um.

    Os encerrados vêm primeiro: no mesmo nome de tabela vale a do pacote vigente.
    """
    pasta = raiz / sistema
    pasta = pasta / "zips" if (pasta / "zips").is_dir() else pasta
    achados: dict[str, tuple[bool, Path]] = {}
    for z in sorted(pasta.glob("*.zip")):  # o carimbo mais novo vem por último
        pacote = ld.pacotes().get((sistema, ld._STAMP.sub("", z.stem).lower()))
        if pacote is not None:
            achados[pacote.arquivo] = (pacote.vigente, z)
    return [z for _, z in sorted(achados.values())]


def ler_campos(zips: list[Path]) -> list[ld.DefCampo]:
    """Linhas dos ``.def`` de cada ZIP (lidos em memória).

    ``arquivo_def`` sai como ``<pacote>/<arquivo>``, a chave de ``defs.toml``.
    """
    campos: list[ld.DefCampo] = []
    for z in zips:
        pacote = ld._STAMP.sub("", z.stem).lower()
        with zipfile.ZipFile(z) as zf:
            for info in zf.infolist():
                if info.filename.lower().endswith(".def"):
                    nome = f"{pacote}/{Path(info.filename).name}"
                    campos.extend(ld.ler_def(zf.read(info), nome))
    return campos


def tipos_do_pacote(zips: list[Path]) -> tuple[dict[str, str], dict[str, int]]:
    """``tipo_tabela`` e largura ``W`` das tabelas citadas (lidas dos pacotes)."""
    tipos: dict[str, str] = {}
    larguras: dict[str, int] = {}
    for z in zips:
        tabelas, _ = ld.ler_pacote(z)
        tipos.update({t.tabela: t.tipo_tabela for t in tabelas})
        larguras.update({t.tabela: t.largura for t in tabelas if t.largura})
    return tipos, larguras


def linhas_de_campos(
    dataset_id: str, contrato_: object, campos: list[ld.DefCampo], sistema: str
) -> list[str]:
    """``dataset\tcampo\tdef\ttabela,tabela`` dos campos que o contrato tem.

    Tabela de outra fonte ou esquema (município, território) só entra quando o campo
    não tem nenhuma do sistema, e uma só: basta para o teste saber que o campo existe.
    """
    do_dataset = ld.campos_do_dataset(dataset_id, contrato_, campos)
    fontes = {f.upper() for c in contrato_.fields for f in c.nome_na_fonte or ()}
    saida: list[str] = []
    for campo in sorted(fontes & set(do_dataset)):
        tabelas = {}
        for linha in do_dataset[campo]:
            tabelas.setdefault(linha.arquivo.rsplit(".", 1)[0], linha.arquivo_def)
        internas = {
            t: d
            for t, d in tabelas.items()
            if ld.eh_dominio(ld.dataset_do_dominio(t, sistema))
        }
        usadas = internas or dict(sorted(tabelas.items())[:1])
        por_def: dict[str, list[str]] = {}
        for tabela, arquivo_def in sorted(usadas.items()):
            por_def.setdefault(arquivo_def, []).append(tabela)
        saida += [
            f"{dataset_id}\t{campo}\t{d}\t{','.join(ts)}" for d, ts in por_def.items()
        ]
    return saida


def imprimir(p: ld.Proposta, formato: str) -> None:
    """Uma proposta, em TSV ou como diff de contrato."""
    if formato == "tsv":
        pos = "" if p.posicao is None else str(p.posicao)
        tam = "" if p.tamanho is None else str(p.tamanho)
        campos = [p.dataset, p.coluna, p.nome_na_fonte, p.def_arquivo, p.dominio]
        campos += [p.tipo_tabela, pos, tam, ",".join(p.agrupamentos), str(p.outras)]
        print("\t".join(campos))
        return
    print(f"--- contratos/{p.dataset}.columns.toml  [{p.coluna}]")
    print(f'+dominio = "{p.dominio}"')
    if p.posicao is not None and (p.posicao != 1 or p.tamanho is not None):
        print(f"+dominio_posicao = {p.posicao}")
    if p.posicao is not None and p.tamanho is not None:
        print(f"+dominio_tamanho = {p.tamanho}")
    if p.agrupamentos:
        lista = ", ".join(f'"{a}"' for a in p.agrupamentos)
        print(f"+dominios_agrupamento = [{lista}]")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("auxiliar", type=Path)
    ap.add_argument("--dataset", action="append", help="só estes datasets")
    ap.add_argument("--formato", choices=["tsv", "diff", "campos"], default="tsv")
    ap.add_argument("--divergencias", action="store_true", help="lista contrato × .def")
    ap.add_argument(
        "--externos",
        type=Path,
        help="grava aqui (TSV) as colunas cujo domínio está em outra fonte/esquema "
        "(base-territorial-conversao, sigtap, ibge-referencia...); não são `dominio`",
    )
    args = ap.parse_args(argv)

    cache: dict[str, tuple[list[ld.DefCampo], dict[str, str], dict[str, int]]] = {}
    externos: list[str] = []
    contagem: Counter[str] = Counter()
    total: Counter[str] = Counter()
    if args.formato == "tsv" and not args.divergencias:
        cols = "dataset coluna nome_na_fonte def dominio tipo_tabela posicao tamanho"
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
            zips = zips_dos_pacotes(args.auxiliar, sistema)
            sem_tipos = args.divergencias or args.formato == "campos"
            tipos_e_larguras = ({}, {}) if sem_tipos else tipos_do_pacote(zips)
            cache[sistema] = (ler_campos(zips), *tipos_e_larguras)
        campos, tipos, larguras = cache[sistema]
        if args.divergencias:
            for linha in ld.divergencias_def(dataset_id, ct, campos):
                print(linha)
            continue
        if args.formato == "campos":
            for linha in linhas_de_campos(dataset_id, ct, campos, sistema):
                print(linha)
            continue
        for p in ld.propor_mapa(dataset_id, ct, campos, sistema, tipos, larguras):
            externos += [
                f"{p.dataset}\t{p.coluna}\t{p.nome_na_fonte}\t{alvo}"
                for alvo in p.externos
            ]
            if not p.dominio:
                continue  # só alvo em outra fonte: não vira `dominio`
            contagem[dataset_id] += 1
            imprimir(p, args.formato)
    if args.externos and not args.divergencias:
        cabecalho = "dataset\tcoluna\tnome_na_fonte\talvo_sugerido"
        args.externos.write_text("\n".join([cabecalho, *externos, ""]), "utf-8")
    if not args.divergencias and args.formato != "campos":
        print(
            f"# colunas com dominio em outra fonte/esquema: {len(externos)}",
            file=sys.stderr,
        )
        print("# colunas mapeadas por dataset (mapeadas/colunas):", file=sys.stderr)
        for dataset_id in sorted(total):
            print(
                f"#   {dataset_id}\t{contagem[dataset_id]}/{total[dataset_id]}",
                file=sys.stderr,
            )
    return 0


if __name__ == "__main__":
    sys.exit(main())
