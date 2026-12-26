"""Base territorial: coleção de 22 datasets no lake, declarados pelo conversor."""

import zipfile
from pathlib import Path

import pytest

pytest.importorskip("polars")
pytest.importorskip("quantilica.analytics.lake")

from datasus_fetcher import (
    lake_dominios,  # noqa: E402
    meta,  # noqa: E402
)
from datasus_fetcher.lake import converter  # noqa: E402
from datasus_fetcher.lake_bases import (  # noqa: E402
    TERRITORIAL_DATASETS,
    TERRITORIAL_TABLES,
)

ZIP = "base-territorial/base-territorial_01-base_territorial_jan25@20250117.zip"


def _zip(path: Path, members: dict[str, bytes]) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, "w") as zf:
        for name, data in members.items():
            zf.writestr(name, data)
    return path


def _raw(tmp_path: Path, extra: dict[str, bytes] | None = None) -> Path:
    raw = tmp_path / "raw"
    _zip(
        raw / ZIP,
        {
            "tb_regiao.csv": b"co_regiao;no_regiao\n1;Norte\n2;Nordeste\n",
            "tb_uf.csv": b"co_uf;ds_sigla\n12;AC\n",
            "tb_regiao_layout.csv": b"campo;tipo\n",
            **(extra or {}),
        },
    )
    return raw


def _gravados(tmp_path: Path) -> list[str]:
    lake = tmp_path / "lake" / "datasus"
    return sorted(p.name for p in lake.iterdir()) if lake.is_dir() else []


def test_vinte_e_duas_tabelas_declaradas() -> None:
    assert len(TERRITORIAL_TABLES) == 22
    assert len(set(TERRITORIAL_DATASETS)) == 22
    assert all(d.startswith("base-territorial-") for d in TERRITORIAL_DATASETS)
    assert "base-territorial-tb-uf" in TERRITORIAL_DATASETS
    assert "base-territorial-rl-municip-regsaud" in TERRITORIAL_DATASETS


def test_datasets_declara_as_tabelas_e_nao_a_colecao_nem_os_mapas() -> None:
    declarados = converter.datasets()
    assert declarados == sorted(declarados)
    assert set(TERRITORIAL_DATASETS) <= set(declarados)
    assert "base-territorial" not in declarados
    assert "base-territorial-mapas" not in declarados
    assert "base-territorial-conversao" in declarados
    assert len(declarados) == len(meta.datasets) - 2 + 22 + len(lake_dominios.DATASETS)


def test_coleta_continua_com_a_colecao_e_os_mapas() -> None:
    # Só a declaração do lake muda; o que o fetcher baixa, não.
    assert "base-territorial" in meta.datasets
    assert "base-territorial-mapas" in meta.datasets
    assert not set(TERRITORIAL_DATASETS) & set(meta.datasets)


def test_convert_sem_filtro_grava_as_tabelas_do_zip(tmp_path: Path) -> None:
    res = converter.convert(_raw(tmp_path), tmp_path / "lake")
    assert res.errors == []
    assert res.converted == 2
    assert _gravados(tmp_path) == [
        "base-territorial-tb-regiao",
        "base-territorial-tb-uf",
    ]


def test_convert_pelo_id_da_pasta_do_bruto_segue_valendo(tmp_path: Path) -> None:
    res = converter.convert(
        _raw(tmp_path), tmp_path / "lake", datasets=["base-territorial"]
    )
    assert res.errors == []
    assert _gravados(tmp_path) == [
        "base-territorial-tb-regiao",
        "base-territorial-tb-uf",
    ]


def test_convert_de_uma_tabela_grava_so_ela(tmp_path: Path) -> None:
    raw = _raw(tmp_path)
    res = converter.convert(raw, tmp_path / "lake", datasets=["base-territorial-tb-uf"])
    assert res.errors == []
    assert res.converted == 1
    assert _gravados(tmp_path) == ["base-territorial-tb-uf"]
    # A segunda rodada pula só a tabela pedida; a outra segue fora.
    again = converter.convert(
        raw, tmp_path / "lake", datasets=["base-territorial-tb-uf"]
    )
    assert (again.converted, again.skipped, again.errors) == (0, 1, [])
    assert _gravados(tmp_path) == ["base-territorial-tb-uf"]


def test_pedido_de_outra_fonte_nao_abre_o_zip(tmp_path: Path) -> None:
    res = converter.convert(
        _raw(tmp_path), tmp_path / "lake", datasets=["base-populacional-ibge-pop"]
    )
    assert (res.converted, res.skipped, res.errors) == (0, 0, [])
    assert _gravados(tmp_path) == []


def test_tabela_fora_da_lista_e_erro_e_nada_e_gravado(tmp_path: Path) -> None:
    raw = _raw(tmp_path, {"tb_nova.csv": b"co_nova;ds_nome\n1;X\n"})
    res = converter.convert(raw, tmp_path / "lake")
    assert res.converted == 0
    assert len(res.errors) == 1
    assert "fora das previstas" in res.errors[0] and "tb_nova" in res.errors[0]
    assert _gravados(tmp_path) == []
    # Também quando só uma tabela conhecida é pedida: a variante é do ZIP.
    res = converter.convert(raw, tmp_path / "lake", datasets=["base-territorial-tb-uf"])
    assert len(res.errors) == 1 and "tb_nova" in res.errors[0]
    assert _gravados(tmp_path) == []
