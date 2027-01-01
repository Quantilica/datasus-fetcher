"""Toda página de conjunto com coluna por época diz o período e onde está a tabela."""

import importlib.util
from pathlib import Path

from datasus_fetcher.meta import datasets as META_DATASETS

_RAIZ = Path(__file__).parents[1]
_SPEC = importlib.util.spec_from_file_location(
    "remissao_epocas", _RAIZ / "scripts" / "remissao_epocas.py"
)
assert _SPEC and _SPEC.loader
remissao = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(remissao)


def test_pagina_de_conjunto_com_epoca_traz_o_bloco_em_dia() -> None:
    velhas = []
    com_epoca = 0
    for dataset_id in META_DATASETS:
        novo = remissao.bloco(dataset_id)
        com_epoca += novo is not None
        arquivo = _RAIZ / "docs" / "datasets" / f"{dataset_id}.md"
        texto = arquivo.read_text("utf-8") if arquivo.is_file() else ""
        if (novo and novo not in texto) or (not novo and remissao.INICIO in texto):
            velhas.append(dataset_id)
    assert com_epoca
    assert not velhas, f"rodar scripts/remissao_epocas.py: {velhas}"
