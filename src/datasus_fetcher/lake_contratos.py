"""Contratos de colunas tipadas do lake para o ``datasus-fetcher``."""

from __future__ import annotations

from collections.abc import Collection
from functools import cache
from importlib.resources import files
from pathlib import Path
from typing import Any

import polars as pl
from quantilica.analytics import lake_tipos
from quantilica.analytics.schema import DataContract

CONTRATOS_PKG = "datasus_fetcher.contratos"


@cache
def contrato(dataset_id: str) -> DataContract:
    """Contrato tipado empacotado de ``dataset_id``."""
    resource = files("datasus_fetcher").joinpath(
        "contratos", f"{dataset_id}.columns.toml"
    )
    if not resource.is_file():
        raise FileNotFoundError(
            f"contrato de colunas ausente para {dataset_id!r}: {resource}"
        )
    return DataContract.from_toml(resource.read_text(encoding="utf-8"))


def conform_staged_parquet(
    path: Path,
    contract: DataContract,
    partition_keys: Collection[str] = (),
) -> tuple[dict[str, int], dict[str, Any], list[str]]:
    """Conforma um Parquet temporário ao contrato, substituindo-o de forma atômica.

    Returns:
        ``(cast_nulls, cast_report, missing_columns)`` da conformação.
    """
    conformed = lake_tipos.conform_polars(
        pl.scan_parquet(path),
        contract,
        partition_keys=partition_keys,
    )
    tmp = path.with_name(path.name + ".typed")
    try:
        frame = conformed.data
        if isinstance(frame, pl.LazyFrame):
            frame.sink_parquet(tmp, compression="lz4", statistics=True)
        else:
            frame.write_parquet(tmp, compression="lz4", statistics=True)
        tmp.replace(path)
    finally:
        tmp.unlink(missing_ok=True)
    return (
        dict(conformed.cast_nulls),
        dict(conformed.cast_report),
        list(conformed.missing),
    )
