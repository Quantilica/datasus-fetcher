"""Documentação dos dados conforme a norma (normas/documentacao-dados no site)."""

from pathlib import Path

from quantilica.core import docs

from datasus_fetcher.lake import converter

# Coletados e não convertidos (`so-bruto`): o conversor não os declara, mas têm página.
SO_BRUTO = ["base-territorial-mapas"]


def test_documentacao_dos_dados() -> None:
    docs.assert_fetcher_docs(
        Path(__file__).parents[1] / "docs",
        [*converter.datasets(), *SO_BRUTO],
        converter.source_id,
    )
