"""Documentação dos dados conforme a norma (normas/documentacao-dados no site)."""

import shutil
from importlib.resources import files
from pathlib import Path

from quantilica.core import docs

from datasus_fetcher.lake import converter

# Coletados e não convertidos (`so-bruto`): o conversor não os declara, mas têm página.
SO_BRUTO = ["base-territorial-mapas"]
# TODO(docs): os datasets `dominio-*` ainda nao tem pagina em `docs/datasets/`; remover
# esta isencao quando as 17 paginas (e os `.schema.json`) forem escritas.
SEM_PAGINA = ("dominio-",)


def test_documentacao_dos_dados(tmp_path: Path) -> None:
    origem = Path(str(files("datasus_fetcher").joinpath("contratos")))
    for arq in origem.glob("*.columns.toml"):
        if not arq.name.startswith(SEM_PAGINA):
            shutil.copy(arq, tmp_path / arq.name)
    com_pagina = [d for d in converter.datasets() if not d.startswith(SEM_PAGINA)]
    docs.assert_fetcher_docs(
        Path(__file__).parents[1] / "docs",
        [*com_pagina, *SO_BRUTO],
        converter.source_id,
        contratos=tmp_path,
    )
