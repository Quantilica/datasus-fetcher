"""Contratos de colunas tipadas do lake para o ``datasus-fetcher``."""

from __future__ import annotations

import re
from collections.abc import Collection
from datetime import date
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


_VERSAO = re.compile(r"@(\d{8})(?=\.|$)")


def geracao_do_arquivo(bruto: Path | str) -> date | None:
    """Data de geração do arquivo bruto, a do carimbo ``@AAAAMMDD`` do nome.

    É a data em que o DATASUS publicou o arquivo; nenhuma data de evento dele pode
    passar dela (``data_maxima = "geracao"`` nos contratos). ``None`` se o nome não
    tem carimbo válido (então a coluna fica sem máxima).
    """
    achado = _VERSAO.search(Path(bruto).name)
    if achado is None:
        return None
    try:
        return date(int(achado[1][:4]), int(achado[1][4:6]), int(achado[1][6:]))
    except ValueError:
        return None


def contrato_do_arquivo(dataset_id: str, bruto: Path | str) -> DataContract:
    """Contrato de ``dataset_id`` com a geração de ``bruto`` (``com_geracao``)."""
    return contrato(dataset_id).com_geracao(geracao_do_arquivo(bruto))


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
