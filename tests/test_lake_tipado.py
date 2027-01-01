"""Tests for typed lake contracts of ``datasus-fetcher``."""

from __future__ import annotations

import json
import zipfile
from importlib.resources import files
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

pytest.importorskip("quantilica.analytics.lake")
pytest.importorskip("polars")

from quantilica.analytics.lake import check_dataset  # noqa: E402
from quantilica.analytics.lake_nomes import verificar_nome  # noqa: E402
from quantilica.analytics.schema import DataContract  # noqa: E402
from quantilica.core.lake import SCHEMA_VERSION  # noqa: E402

from datasus_fetcher import lake_dominios  # noqa: E402
from datasus_fetcher.lake import SOURCE_ID, contrato, converter  # noqa: E402
from tests.test_reader_strict import make_dbf  # noqa: E402


def _contratos_empacotados() -> list[Path]:
    pasta = Path(str(files("datasus_fetcher").joinpath("contratos")))
    return sorted(pasta.glob("*.columns.toml"))


def _zip(path: Path, members: dict[str, bytes]) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, "w") as zf:
        for name, data in members.items():
            zf.writestr(name, data)
    return path


# 133 datasets de coleta/base + os de `lake_dominios` (dominio-*).
ESPERADOS = 133 + len(lake_dominios.DATASETS)


def test_contratos_empacotados_validos_e_sem_orfaos() -> None:
    arquivos = _contratos_empacotados()
    assert arquivos, "nenhum contrato encontrado em datasus_fetcher/contratos"
    conhecidos = set(converter.datasets())
    assert len(arquivos) == ESPERADOS == len(conhecidos), (
        f"esperava {ESPERADOS} contratos e datasets; "
        f"contratos={len(arquivos)}, datasets={len(conhecidos)}"
    )
    for caminho in arquivos:
        dataset_id = caminho.name.removesuffix(".columns.toml")
        assert dataset_id in conhecidos, f"contrato órfão: {caminho.name}"
        c = contrato(dataset_id)
        assert isinstance(c, DataContract)
        assert c.dataset_id == dataset_id
        assert c.check_definition() is None
        assert c.conformado
        for campo in c.fields:
            assert verificar_nome(campo.name) == [], f"{dataset_id}.{campo.name}"
            assert campo.description and campo.description.strip().endswith("."), (
                f"{dataset_id}.{campo.name}: descrição ausente ou sem ponto final"
            )


def test_base_populacional_e_conversao_tipados(tmp_path: Path) -> None:
    raw = tmp_path / "raw"
    pop_dbf = make_dbf(
        tmp_path / "pop22.dbf",
        [
            ("MUNIC_RES", "C", 6, 0),
            ("ANO", "N", 4, 0),
            ("SEXO", "C", 1, 0),
            ("SITUACAO", "C", 1, 0),
            ("FXETARIA", "C", 4, 0),
            ("POPULACAO", "N", 8, 0),
        ],
        [("010001", "2022", "1", "1", "0004", "1234")],
    )
    _zip(
        raw
        / "base-populacional-ibge-pop/2022"
        / "base-populacional-ibge-pop_2022-br@20240101.zip",
        {"POPBR22.DBF": pop_dbf.read_bytes()},
    )
    cnv = "1 6\r\n      1  12001 Alto Acre         120005,120010\r\n"
    _zip(
        raw / "base-territorial-conversao/base-territorial-conversao_ac@20261015.zip",
        {"AC_regsaud.cnv": cnv.encode("latin-1")},
    )
    res = converter.convert(raw, tmp_path / "lake")
    assert res.errors == []
    assert res.converted == 2

    pop_dir = tmp_path / "lake" / SOURCE_ID / "base-populacional-ibge-pop"
    assert check_dataset(pop_dir) == []
    pop_pq = next(pop_dir.rglob("*.parquet"))
    pf = pq.ParquetFile(pop_pq)
    types = {f.name: f.type for f in pf.schema_arrow}
    assert types["codigo_municipio_ibge"] == pa.string()
    assert types["quantidade_populacao"] == pa.int32()
    assert types["sigla_uf_arquivo"] == pa.string()
    assert "uf" not in types
    assert pa.large_string() not in types.values()
    assert pa.null() not in types.values()
    pop_tbl = pq.read_table(pop_pq)
    assert pop_tbl["codigo_municipio_ibge"].to_pylist() == ["010001"]
    assert pop_tbl["sigla_uf_arquivo"].to_pylist() == ["br"]
    pop_members = json.loads(pf.schema_arrow.metadata[b"quantilica.members"])
    assert all(not m.get("missing_columns") for m in pop_members.values())
    desc = json.loads((pop_dir / "_dataset.json").read_text(encoding="utf-8"))
    assert desc["schema_version"] == SCHEMA_VERSION
    assert desc["contract_id"] == "base-populacional-ibge-pop"

    cnv_dir = tmp_path / "lake" / SOURCE_ID / "base-territorial-conversao"
    assert check_dataset(cnv_dir) == []
    cnv_pq = next(cnv_dir.rglob("*.parquet"))
    cnv_pf = pq.ParquetFile(cnv_pq)
    ctypes = {f.name: f.type for f in cnv_pf.schema_arrow}
    assert ctypes["sequencia"] == pa.int32()
    assert ctypes["nivel"] == pa.int32()
    assert ctypes["codigo"] == pa.string()
    assert ctypes["sigla_uf_arquivo"] == pa.string()
    assert "uf" not in ctypes
    assert pq.read_table(cnv_pq)["sigla_uf_arquivo"].to_pylist() == ["ac", "ac"]
    cnv_members = json.loads(cnv_pf.schema_arrow.metadata[b"quantilica.members"])
    assert all(not m.get("missing_columns") for m in cnv_members.values())


def test_base_territorial_tb_municip_tb_uf_e_rl(tmp_path: Path) -> None:
    raw = tmp_path / "raw"
    tb_mun = (
        "CO_MUNICIP;CO_MUNICDV;CO_STATUS;CO_TIPO;DS_NOME;UF;MACRORREGI;DS_NOMEPAD;"
        "DS_OBSERV;CO_REGIAO;CO_UF;CO_ALTER;CO_ALTERDV;IN_CAPITAL;IN_AMAZLEG;"
        "IN_SEMIAR;IN_FRONTZN;DT_INSTAL;DT_EXTIN;CO_SUCESS;NU_ORDEM;NU_ORDMAP;"
        "NU_LATITUD;NU_LONGIT;NU_ALTITUD;NU_AREA\n"
        "110001;1100015;ATIVO;ATIVO;Alta Floresta;RO;1101;ALTA FLORESTA;S;1;11;;;"
        "N;S;N;S;1986;;;-;;-11,93554;-61,99982;330;7066,702\n"
        "110002;1100023;ATIVO;ATIVO;Exemplo;MT;1101;EXEMPLO;S;5;51;;;"
        "N;S;N;N;1977;;;-;;-13.50890;-55.15139;300;1234,5\n"
    )
    tb_mun = tb_mun.replace(";;-;;", ";;;;")
    tb_uf = (
        "CO_UF;DS_SIGLA;CO_STATUS;DS_NOME;DS_NOMEPAD;CO_SUCESS;CO_REGIAO;NU_AREA\n"
        "11;RO;ATIVO;Rondonia;RONDONIA;1;34082366;1\n"
    )
    rl_div = "CO_MUNICIP;CO_DIVADM\n110001;1101\n"
    _zip(
        raw / "base-territorial/base-territorial@20260624.zip",
        {
            "tb_municip.csv": tb_mun.encode("latin-1"),
            "tb_uf.csv": tb_uf.encode("latin-1"),
            "rl_municip_divadm.csv": rl_div.encode("latin-1"),
        },
    )
    res = converter.convert(raw, tmp_path / "lake")
    assert res.errors == [], res.errors
    assert res.converted == 3

    mun_dir = tmp_path / "lake" / SOURCE_ID / "base-territorial-tb-municip"
    assert check_dataset(mun_dir) == []
    mun_pq = next(mun_dir.rglob("*.parquet"))
    mtypes = {f.name: f.type for f in pq.ParquetFile(mun_pq).schema_arrow}
    assert mtypes["codigo_municipio_ibge"] == pa.string()
    assert mtypes["capital"] == pa.bool_()
    assert mtypes["amazonia_legal"] == pa.bool_()
    assert mtypes["ano_instalacao"] == pa.int32()
    assert mtypes["altitude"] == pa.int32()
    assert mtypes["latitude"] == pa.float64()
    assert mtypes["longitude"] == pa.float64()
    assert mtypes["area_km2"] == pa.float64()
    assert pa.large_string() not in mtypes.values()
    assert pa.null() not in mtypes.values()
    t = pq.read_table(mun_pq)
    assert t["latitude"].to_pylist() == pytest.approx([-11.93554, -13.50890])
    assert t["area_km2"].to_pylist() == pytest.approx([7066.702, 1234.5])
    assert t["amazonia_legal"].to_pylist() == [True, True]

    uf_dir = tmp_path / "lake" / SOURCE_ID / "base-territorial-tb-uf"
    assert check_dataset(uf_dir) == []
    uf_pq = next(uf_dir.rglob("*.parquet"))
    utypes = {f.name: f.type for f in pq.ParquetFile(uf_pq).schema_arrow}
    assert utypes["codigo_regiao"] == pa.string()
    assert utypes["ordem"] == pa.int32()
    ut = pq.read_table(uf_pq)
    assert ut["codigo_regiao"].to_pylist() == ["1"]
    assert ut["ordem"].to_pylist() == [1]


def test_base_territorial_coluna_extra_falha(tmp_path: Path) -> None:
    raw = tmp_path / "raw"
    _zip(
        raw / "base-territorial/base-territorial@20260624.zip",
        {"tb_regiao.csv": b"co_regiao;no_regiao;extra_inesperada\n1;Norte;x\n"},
    )
    res = converter.convert(raw, tmp_path / "lake")
    assert res.converted == 0
    assert len(res.errors) == 1
    assert "extra_inesperada" in res.errors[0]


def test_grupo_tipado_multimembro_e_pool_paralelo(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Dois membros em ``write_group`` com colunas ausentes distintas no pool."""
    from datasus_fetcher import _decode_pool

    raw = tmp_path / "raw" / "pce" / "2026"
    raw.mkdir(parents=True)
    comum = [
        ("ID_UF", "C", 2, 0),
        ("ID_DISTR", "C", 8, 0),
        ("ID_LOC", "C", 12, 0),
        ("DT_COMP", "C", 6, 0),
        ("QT_POP", "C", 6, 0),
        ("QT_17", "C", 5, 0),
        ("QT_NRECOL", "C", 9, 0),
    ]
    # AC traz SG_UF (sem CS_FASE/NU_FASE); AL traz CS_FASE/NU_FASE (sem SG_UF).
    make_dbf(
        raw / "pce_2026-ac@20260603.dbf",
        [*comum, ("SG_UF", "C", 2, 0)],
        [("12", "\x00" * 8, "120001000001", "202601", ".", "\x00" * 5, "-2", "AC")],
    )
    make_dbf(
        raw / "pce_2026-al@20260603.dbf",
        [*comum, ("CS_FASE", "C", 1, 0), ("NU_FASE", "N", 2, 0)],
        [("27", "01", "270001000001", "202601", "150", "3", "10", "1", "2")],
    )
    monkeypatch.setenv("DATASUS_DECODE_WORKERS", "2")
    monkeypatch.setattr(_decode_pool, "MIN_PARALLEL_BYTES", 0)

    lake = tmp_path / "lake"
    res = converter.convert(tmp_path / "raw", lake, datasets=["pce"])
    assert res.errors == [], res.errors
    assert res.converted == 2
    assert res.fallbacks == 0

    ds_dir = lake / SOURCE_ID / "pce"
    assert check_dataset(ds_dir) == []
    pfile = next(ds_dir.rglob("*.parquet"))
    pf = pq.ParquetFile(pfile)
    types = {f.name: f.type for f in pf.schema_arrow}
    assert types["competencia"] == pa.date32()
    assert types["quantidade_populacao_trabalhada"] == pa.int32()
    assert types["quantidade_ovos_17_ou_mais"] == pa.int32()
    assert types["quantidade_nao_recolhidos"] == pa.int32()
    assert types["numero_fase"] == pa.int32()
    assert types["sigla_uf_arquivo"] == pa.string()
    assert "uf" not in types
    assert pa.large_string() not in types.values()
    assert pa.null() not in types.values()
    tbl = pq.read_table(pfile).sort_by([("sigla_uf_arquivo", "ascending")])
    assert tbl["sigla_uf_arquivo"].to_pylist() == ["ac", "al"]
    assert tbl["quantidade_populacao_trabalhada"].to_pylist() == [None, 150]
    assert tbl["quantidade_ovos_17_ou_mais"].to_pylist() == [None, 3]
    assert tbl["quantidade_nao_recolhidos"].to_pylist() == [-2, 10]
    assert tbl["codigo_distrito_saude"].to_pylist() == [None, "01"]
    assert tbl["sigla_uf"].to_pylist() == ["AC", None]
    assert tbl["codigo_fase"].to_pylist() == [None, "1"]
    members = json.loads(pf.schema_arrow.metadata[b"quantilica.members"])
    assert "sigla_uf_arquivo" not in members["pce_2026-ac"].get("missing_columns", [])
    assert "codigo_fase" in members["pce_2026-ac"].get("missing_columns", [])
    assert "sigla_uf" in members["pce_2026-al"].get("missing_columns", [])
