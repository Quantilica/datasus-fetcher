"""Documentação dos dados conforme a norma (normas/documentacao-dados no site)."""

import shutil
from importlib.resources import files
from pathlib import Path

from quantilica.core import docs

from datasus_fetcher.lake import converter

# Coletados e não convertidos (`so-bruto`): o conversor não os declara, mas têm página.
SO_BRUTO = ["base-territorial-mapas"]


def test_documentacao_dos_dados(tmp_path: Path) -> None:
    origem = Path(str(files("datasus_fetcher").joinpath("contratos")))
    for arq in origem.glob("*.columns.toml"):
        shutil.copy(arq, tmp_path / arq.name)
    docs.assert_fetcher_docs(
        Path(__file__).parents[1] / "docs",
        [*converter.datasets(), *SO_BRUTO],
        converter.source_id,
        contratos=tmp_path,
    )
