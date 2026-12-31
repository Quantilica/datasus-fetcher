"""Contagem de ``scripts/cobertura_dominios.py`` sobre um lake pequeno."""

import importlib.util
from pathlib import Path

import polars as pl
import pytest

pytest.importorskip("duckdb")

_SCRIPT = Path(__file__).parents[1] / "scripts" / "cobertura_dominios.py"
_SPEC = importlib.util.spec_from_file_location("cobertura_dominios", _SCRIPT)
assert _SPEC and _SPEC.loader
cobertura = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(cobertura)


def test_contar_valores_por_coluna(tmp_path: Path) -> None:
    pasta = tmp_path / "datasus" / "x"
    (pasta / "ano=2020").mkdir(parents=True)
    pl.DataFrame({"sexo": ["1", "3", "1", None]}).write_parquet(
        pasta / "ano=2020" / "a.parquet"
    )
    quadro = cobertura.contar(pasta, ["sexo", "coluna_ausente"], "1GB")
    contagem = {(c, v): n for c, v, n in quadro.iter_rows()}
    assert contagem == {("sexo", "1"): 2, ("sexo", "3"): 1, ("sexo", None): 1}
