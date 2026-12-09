"""Catálogo de datasets e sistemas do DATASUS.

O catálogo é estático em ``meta.datasets`` (o que cada dataset é e onde estão os
arquivos no FTP) e ``meta.SYSTEM_DATASETS`` (os datasets de cada sistema, derivado
do campo ``group``). Estes testes travam a estrutura que o ``list``, o ``sync`` e o
``convert`` consomem, sem rede: os nomes de arquivo e as versões são descobertos na
execução, mas a declaração do catálogo é local.
"""

from __future__ import annotations

import pytest

from datasus_fetcher import meta

_PERIOD_FIELDS = ("dir", "filename_prefix", "filename_pattern", "extension")


def test_catalogo_nao_esta_vazio() -> None:
    assert meta.datasets
    assert meta.datasets_groups


def test_cada_dataset_declara_nome_grupo_periodos_e_particoes() -> None:
    for dataset_id, cfg in meta.datasets.items():
        assert cfg["name"], f"{dataset_id}: nome vazio"
        assert cfg["name"] == cfg["name"].strip(), f"{dataset_id}: nome com espaço"
        assert cfg["periods"], f"{dataset_id}: sem períodos"
        assert cfg["partition"], f"{dataset_id}: sem partições"
        assert all(isinstance(col, str) and col for col in cfg["partition"])


def test_cada_periodo_declara_os_campos_do_ftp() -> None:
    for dataset_id, cfg in meta.datasets.items():
        for period in cfg["periods"]:
            for field in _PERIOD_FIELDS:
                assert field in period, f"{dataset_id}: período sem {field}"
            assert str(period["dir"]).startswith("/"), (
                f"{dataset_id}: diretório não absoluto: {period['dir']!r}"
            )


def test_grupo_de_cada_dataset_existe_no_catalogo_de_sistemas() -> None:
    for dataset_id, cfg in meta.datasets.items():
        assert cfg["group"] in meta.datasets_groups, (
            f"{dataset_id}: grupo desconhecido {cfg['group']!r}"
        )


def test_system_datasets_deriva_do_grupo_de_cada_dataset() -> None:
    esperado = {
        system: tuple(
            sorted(ds for ds, cfg in meta.datasets.items() if cfg["group"] == system)
        )
        for system in meta.datasets_groups
    }
    assert meta.SYSTEM_DATASETS == esperado
    assert all(meta.SYSTEM_DATASETS.values()), "sistema sem datasets"


def test_get_system_datasets_resolve_sem_diferenciar_caixa() -> None:
    assert meta.get_system_datasets("SINASC") == meta.SYSTEM_DATASETS["sinasc"]
    assert meta.get_system_datasets("  Sih ") == meta.SYSTEM_DATASETS["sih"]


def test_get_system_datasets_desconhecido_levanta_key_error() -> None:
    with pytest.raises(KeyError, match="Unknown system"):
        meta.get_system_datasets("nao-existe")


def test_expand_systems_aceita_sistema_e_dataset_e_deduplica() -> None:
    esperado = sorted(meta.SYSTEM_DATASETS["sinasc"])
    assert meta.expand_systems(["SINASC", "sinasc-dn"]) == esperado
    assert meta.expand_systems(None) == []
    assert meta.expand_systems([]) == []


def test_expand_systems_desconhecido_levanta_key_error() -> None:
    with pytest.raises(KeyError, match="Unknown system or dataset"):
        meta.expand_systems(["nao-existe"])
