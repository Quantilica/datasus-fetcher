"""UF sem registros (o DATASUS publica) dentro de um período de várias UFs.

O quadro vazio saía de ``wrangle_datasus`` como veio do cabeçalho do .dbf: nomes em
maiúsculas e a coluna ``_deleted``. Ao lado das outras UFs (minúsculas, sem
``_deleted``) o escritor do lake via colunas que "o grupo não tem" e recusava o
período inteiro, mesmo com a união dos tipos declarada.
"""

from __future__ import annotations

import struct
from pathlib import Path

import polars as pl
import pytest

pytest.importorskip("quantilica.analytics.lake")
pytest.importorskip("duckdb")

from quantilica.analytics.lake import check_dataset, scan_dataset  # noqa: E402

import datasus_fetcher.lake as lake_module  # noqa: E402
from datasus_fetcher import reader  # noqa: E402
from datasus_fetcher.lake import SOURCE_ID, converter  # noqa: E402

FIXTURE_DBC = Path(__file__).parent / "fixtures" / "DOAC1996.dbc"
# Fim de fluxo do PKWARE implode (sem nenhum literal), como o DATASUS grava o
# .dbc de um arquivo sem registros.
FIM_DE_FLUXO = bytes.fromhex("000601ff")


def _escrever_dbc_vazio(destino: Path) -> None:
    """O fixture com zero registros: mesmo cabeçalho, nenhum dado."""
    dados = FIXTURE_DBC.read_bytes()
    tamanho_cabecalho = struct.unpack("<H", dados[8:10])[0]
    destino.write_bytes(
        dados[:4]
        + struct.pack("<I", 0)
        + dados[8:tamanho_cabecalho]
        + dados[tamanho_cabecalho : tamanho_cabecalho + 4]
        + FIM_DE_FLUXO
    )


def test_membro_sem_registros_sai_com_as_colunas_dos_outros(tmp_path: Path) -> None:
    vazio = tmp_path / "DORO1996.dbc"
    _escrever_dbc_vazio(vazio)

    cheio = reader.read_dbc(FIXTURE_DBC, clean=True, dataset="sim-do-cid10")
    sem_linhas = reader.read_dbc(vazio, clean=True, dataset="sim-do-cid10")

    assert sem_linhas.height == 0
    assert sem_linhas.columns == cheio.columns
    assert sem_linhas.schema == cheio.schema
    assert "_deleted" not in sem_linhas.columns


def test_wrangle_do_quadro_vazio_minuscula_os_nomes() -> None:
    quadro = pl.DataFrame(
        schema={"UF_ZI": pl.String, "QT_DIARIAS": pl.Int64, "_deleted": pl.Boolean}
    )

    limpo = reader.wrangle_datasus(quadro, dataset="sih-rj")

    assert limpo.height == 0
    assert limpo.columns == ["uf_zi", "qt_diarias"]


def test_periodo_com_uf_sem_registros_e_gravado(tmp_path: Path) -> None:
    raw, lake = tmp_path / "raw", tmp_path / "lake"
    raw.mkdir()
    (raw / "DOAC1996.dbc").write_bytes(FIXTURE_DBC.read_bytes())
    (raw / "DOSP1996.dbc").write_bytes(FIXTURE_DBC.read_bytes())
    _escrever_dbc_vazio(raw / "DORO1996.dbc")

    res = converter.convert(raw, lake)

    assert not res.errors, res.errors
    assert (res.converted, res.skipped, res.fallbacks) == (3, 0, 0)
    dataset = lake / SOURCE_ID / "sim-do-cid10"
    assert check_dataset(dataset) == []
    df = scan_dataset(dataset).collect()
    assert df.height == 2 * 2263
    assert df["uf"].unique().sort().to_list() == ["ac", "sp"]
    assert [c for c in df.columns if c != c.lower()] == []
    assert "_deleted" not in df.columns


def test_periodo_com_uf_sem_registros_e_outra_com_coluna_a_mais(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Como o ``resp``: uma UF traz colunas que as outras não têm, e outra é vazia."""
    real = lake_module._write_member

    def com_coluna_a_mais(path: Path, dataset_id: str, out: Path) -> None:
        real(path, dataset_id, out)
        if path.name.startswith("DOSP"):
            frame = pl.read_parquet(out).with_columns(
                pl.lit("x").alias("frequencia"), pl.lit(7).alias("id_mn_resi")
            )
            frame.write_parquet(out, compression="lz4")

    monkeypatch.setattr(lake_module, "_write_member", com_coluna_a_mais)
    raw, lake = tmp_path / "raw", tmp_path / "lake"
    raw.mkdir()
    (raw / "DOAC1996.dbc").write_bytes(FIXTURE_DBC.read_bytes())
    (raw / "DOSP1996.dbc").write_bytes(FIXTURE_DBC.read_bytes())
    _escrever_dbc_vazio(raw / "DORO1996.dbc")

    res = converter.convert(raw, lake)

    assert not res.errors, res.errors
    assert (res.converted, res.skipped, res.fallbacks) == (3, 0, 1)
    df = scan_dataset(lake / SOURCE_ID / "sim-do-cid10").collect()
    assert df.height == 2 * 2263
    assert df.filter(pl.col("uf") == "ac")["frequencia"].null_count() == 2263
    assert df.filter(pl.col("uf") == "sp")["id_mn_resi"].unique().to_list() == [7]
    assert [c for c in df.columns if c != c.lower()] == []
