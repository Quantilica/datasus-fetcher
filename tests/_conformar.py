"""Conformação ao contrato do dataset, como a conversão do lake a faz."""

from __future__ import annotations

from typing import Any

import polars as pl
from quantilica.analytics import lake_tipos

from datasus_fetcher import reader
from datasus_fetcher.lake_contratos import contrato_do_arquivo


def conformar(
    frame: pl.DataFrame,
    dataset: str,
    bruto: str = "x@20991231.dbc",
    *,
    limpar: bool = True,
) -> tuple[pl.DataFrame, dict[str, Any]]:
    """``(quadro, cast_nulls)``: ``wrangle_datasus`` e depois o contrato de ``dataset``.

    ``bruto`` só dá o nome de arquivo de onde sai a data de geração
    (``data_maxima = "geracao"``). Sem recusa: o contrato do DATASUS aceita tudo.
    """
    if limpar:
        frame = reader.wrangle_datasus(frame, dataset=dataset)
    res = lake_tipos.conform_polars(frame.lazy(), contrato_do_arquivo(dataset, bruto))
    data = res.data
    if isinstance(data, pl.LazyFrame):
        data = data.collect()
    return data, dict(res.cast_nulls)
