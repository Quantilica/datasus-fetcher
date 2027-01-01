"""Categorias dos dicionários oficiais do SINAN para os campos ligados a domínio.

Lê os ``*_DIC_DADOS.pdf`` de dentro do ``Docs_TAB_SINAN.zip`` (em memória, sem extrair)
e grava, para cada coluna dos contratos do SINAN, o que o dicionário diz de cada código
(as colunas sem domínio entram para que uma ligação nova já venha conferida).
``conferir_dominios.py`` usa a saída para julgar o código frequente que sai com rótulo
genérico ("Ign/Branco" e afins).

Uso (o ``pdfplumber`` não é dependência do projeto)::

    uv run --with pdfplumber python scripts/extrair_categorias_sinan.py <zip>
        [--saida tests/fixtures/dominios/categorias_sinan.tsv]

A leitura das tabelas dos PDFs é aproximada: campo sem linha na saída é campo não
conferido (o script diz quantas ligações ficaram assim), não campo aprovado.
"""

from __future__ import annotations

import argparse
import io
import re
import sys
import zipfile
from collections import defaultdict
from pathlib import Path

from datasus_fetcher.lake_contratos import contrato
from datasus_fetcher.meta import datasets as META_DATASETS

#: Dicionários de cada agravo; os campos comuns a todos estão em ``NINDIN``.
DICIONARIOS = {
    "acbi": "ACBION",
    "acgr": "ACGRN",
    "aida": "AIDSAN",
    "aidc": "AIDSCN",
    "anim": "ANIMPN",
    "botu": "BOTUN",
    "canc": "CANCN",
    "chag": "CHAGAN",
    "chik": "DENGON",
    "cole": "COLEN",
    "coqu": "COQUEN",
    "deng": "DENGON",
    "derm": "DERMN",
    "dift": "DIFTEN",
    "esqu": "ESQUIN",
    "exan": "EXANT",
    "fmac": "FMACUN",
    "ftif": "FTIFON",
    "hans": "HANSN",
    "hant": "HANTAN",
    "hepa": "HEPANET",
    "hiva": "HIVAN",
    "hivc": "HIVCN",
    "hive": "HIVCR",
    "hivg": "HIVG",
    "iexo": "IEXOGN",
    "leiv": "LEISHN",
    "lept": "LEPTON",
    "lerd": "LERDN",
    "ltan": "LTAN",
    "mala": "MALAN",
    "meni": "MENIN",
    "ment": "MENTN",
    "pair": "PAIRN",
    "pest": "PESTEN",
    "pfan": "PFAN",
    "pneu": "PNEUN",
    "raiv": "RAIVAN",
    "sdta": "SDTA",
    "sifc": "SIFICN",
    "sifg": "SIFIGEN",
    "src": "SRCN",
    "teta": "TETACN",
    "tetn": "TETANN",
    "tube": "TUBEN",
    "viol": "VIOLEN",
}
#: Dicionários com outro padrão de nome.
OUTROS_NOMES = {
    "antr": "DIC_DADOS_anti_rabico_v5.1",
    "rota": "DIC_DADOS_ROTA_NET_v5.1",
}
COMUM = "NINDIN_DIC_DADOS"

_NA_CELULA = re.compile(
    r"(?m)^\s*[\-•]?\s*(\d{1,3}|[A-Z])\s*(?:[-–—.=:)]|\s-\s)\s*(?!\d)\S"
)
_CAMPO = re.compile(r"[A-Z][A-Z0-9_\-]{1,11}")
_CATEGORIA = re.compile(
    r"^\s*[\-•\uf0b7]?\s*(?:(\d{1,3})\s*(?:[-–—.=:)]\s*|\s+)(?![ªº°a-z]{1}\s)"
    r"|([A-Z])\s*[-–—.=:)]\s*)(\S.*)$"
)
_EM_LINHA = re.compile(r"(?<=[^\s\d=])\s*;?\s+(?=\d{1,2}\s*[-–=.]\s*[A-Za-zÀ-ú])")


def codigo_sem_zeros(codigo: str) -> str:
    """``06`` e ``6`` são a mesma categoria."""
    return (codigo.lstrip("0") or "0") if codigo.isdigit() else codigo


def categorias_de_texto(texto: str, acumulado: dict[str, str]) -> None:
    """Junta a ``acumulado`` os pares código/rótulo de uma célula do dicionário."""
    linhas: list[str] = []
    for linha in texto.split("\n"):
        linhas += _EM_LINHA.split(linha)
    ultimo = None
    for linha in linhas:
        achado = _CATEGORIA.match(linha)
        if achado:
            codigo = codigo_sem_zeros(achado.group(1) or achado.group(2))
            ultimo = None if codigo in acumulado else codigo
            acumulado.setdefault(codigo, achado.group(3).strip(" ;,"))
        elif ultimo and linha.strip():
            acumulado[ultimo] += " " + linha.strip()


def campos_do_pdf(dados: bytes) -> dict[str, dict[str, str]]:
    """``{campo do DBF: {código: rótulo}}`` das tabelas de um dicionário."""
    import pdfplumber  # pyright: ignore[reportMissingImports]

    saida: dict[str, dict[str, str]] = defaultdict(dict)
    atual = ""
    with pdfplumber.open(io.BytesIO(dados)) as pdf:
        for pagina in pdf.pages:
            for tabela in pagina.extract_tables():
                for linha in tabela:
                    celulas = [(c or "").strip() for c in linha]
                    cheias = [(i, c) for i, c in enumerate(celulas) if c]
                    if not cheias:
                        continue
                    campo = "".join(cheias[-1][1].split())
                    if not _CAMPO.fullmatch(campo):
                        campo = cheias[-1][1].split("\n")[0].strip()
                    tem_campo = bool(_CAMPO.fullmatch(campo)) and len(cheias) > 1
                    candidatas = [
                        (len(_NA_CELULA.findall(c)), -i, c)
                        for i, c in cheias
                        if i > 0 and _NA_CELULA.search(c)
                    ]
                    categorias = max(candidatas)[2] if candidatas else ""
                    if tem_campo:
                        atual = campo
                        categorias_de_texto(categorias, saida[atual])
                    elif atual and categorias and cheias[0][0] != 0:
                        categorias_de_texto(categorias, saida[atual])
    return saida


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("zip", type=Path, help="Docs_TAB_SINAN.zip")
    ap.add_argument(
        "--saida",
        type=Path,
        default=Path("tests/fixtures/dominios/categorias_sinan.tsv"),
    )
    args = ap.parse_args(argv)

    with zipfile.ZipFile(args.zip) as zf:
        membros = {Path(n).stem: n for n in zf.namelist() if n.lower().endswith(".pdf")}
        lidos: dict[str, dict[str, dict[str, str]]] = {}

        def dicionario(nome: str) -> dict[str, dict[str, str]]:
            if nome not in lidos:
                print(nome, file=sys.stderr, flush=True)
                membro = membros.get(nome)
                lidos[nome] = campos_do_pdf(zf.read(membro)) if membro else {}
            return lidos[nome]

        saida = ["dataset\tcoluna\tcodigo\tcategoria\tdicionario"]
        sem, com = 0, 0
        for dataset_id in sorted(d for d in META_DATASETS if d.startswith("sinan-")):
            agravo = dataset_id.split("-", 1)[1]
            nomes = [COMUM]
            if agravo in DICIONARIOS:
                nomes.insert(0, f"{DICIONARIOS[agravo]}_DIC_DADOS")
            if agravo in OUTROS_NOMES:
                nomes.insert(0, OUTROS_NOMES[agravo])
            if agravo == "iexo":
                nomes.insert(1, "DIC_DADOS_Intoxicacao_Exogena")
            for campo in contrato(dataset_id).fields:
                fontes = [str(f).upper() for f in campo.nome_na_fonte or ()]
                achadas, onde = {}, ""
                for nome in nomes:
                    lido = dicionario(nome)
                    for fonte in fontes:
                        achadas = lido.get(fonte) or lido.get(fonte[:10]) or {}
                        if achadas:
                            break
                    if achadas:
                        onde = nome
                        break
                if campo.dominio:
                    com, sem = com + bool(achadas), sem + (not achadas)
                for codigo, rotulo in sorted(achadas.items()):
                    rotulo = " ".join(rotulo.split())[:80]
                    saida.append(
                        f"{dataset_id}\t{campo.name}\t{codigo}\t{rotulo}\t{onde}"
                    )
    args.saida.write_text("\n".join(saida) + "\n", "utf-8")
    print(f"colunas ligadas com categorias={com} sem={sem}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
