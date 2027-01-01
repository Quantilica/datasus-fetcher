"""Escreve, na página de cada conjunto com coluna por época, a remissão ao período.

O bloco entre as marcas sai dos contratos (``dominios_por_epoca``) e dos anos sem
período que ``conferir_dominios.py`` achou no dado (``buracos.tsv``).
``tests/test_remissao_epocas.py`` falha se a página ficar para trás::

    python scripts/remissao_epocas.py
"""

from __future__ import annotations

from pathlib import Path

from datasus_fetcher.lake_contratos import contrato
from datasus_fetcher.meta import datasets as META_DATASETS

RAIZ = Path(__file__).parents[1]
BURACOS = RAIZ / "tests" / "fixtures" / "dominios" / "buracos.tsv"
INICIO = "<!-- gerado:epocas -->"
FIM = "<!-- /gerado:epocas -->"


def _quando(valor: str) -> str:
    ano, _, mes = valor.partition("-")
    return f"{mes}/{ano}" if mes else ano


def _periodo(desde: str | None, ate: str | None) -> str:
    if desde and ate:
        return _quando(desde) if desde == ate else f"{_quando(desde)} a {_quando(ate)}"
    if desde:
        return f"de {_quando(desde)} em diante"
    return f"até {_quando(ate)}" if ate else "todo o período"


def _sem_rotulo() -> dict[tuple[str, str], str]:
    linhas = BURACOS.read_text("utf-8").split("\n")[1:]
    campos = [x.split("\t") for x in linhas if x]
    return {(ds, col): anos for ds, col, anos, _ in campos}


def bloco(dataset_id: str) -> str | None:
    """O bloco da página de ``dataset_id``; ``None`` sem coluna por época."""
    try:
        campos = contrato(dataset_id).fields
    except FileNotFoundError:
        return None
    buracos = _sem_rotulo()
    itens = []
    for coluna in campos:
        if not coluna.dominios_por_epoca:
            continue
        periodos = "; ".join(
            f"{_periodo(p.desde, p.ate)} (`{p.dominio}`)"
            for p in coluna.dominios_por_epoca
        )
        item = f"  - `{coluna.name}`: {periodos}."
        if anos := buracos.get((dataset_id, coluna.name)):
            item += f" Sem rótulo no dado em {anos.replace('-', ' a ')}."
        itens.append(item)
    if not itens:
        return None
    return "\n".join(
        [
            INICIO,
            "- **Rótulo por época:** nestas colunas o código muda de sentido com o "
            "tempo, e a tabela de cada período está em "
            "[`dominio-epocas`](dominio-epocas.md). Fora dos períodos abaixo a "
            "linha fica sem rótulo, de propósito.",
            *itens,
            FIM,
        ]
    )


def pagina(texto: str, novo: str | None) -> str:
    """``texto`` com o bloco posto (ou trocado, ou tirado) em "Cuidados de uso"."""
    if INICIO in texto:
        antes, resto = texto.split(INICIO, 1)
        depois = resto.split(FIM + "\n", 1)[1]
        texto = antes + depois
    if novo is None:
        return texto
    titulo = "## Cuidados de uso\n\n"
    antes, depois = texto.split(titulo, 1)
    return f"{antes}{titulo}{novo}\n{depois}"


def main() -> int:
    for dataset_id in META_DATASETS:
        arquivo = RAIZ / "docs" / "datasets" / f"{dataset_id}.md"
        novo = bloco(dataset_id)
        if not arquivo.is_file():
            if novo:
                raise SystemExit(f"{dataset_id}: sem página")
            continue
        texto = arquivo.read_text("utf-8")
        if (atualizado := pagina(texto, novo)) != texto:
            arquivo.write_text(atualizado, "utf-8")
            print(arquivo.name)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
