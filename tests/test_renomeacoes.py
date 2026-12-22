"""Testes da regra de renomeação de arquivos preliminares do DATASUS."""

from __future__ import annotations

import pytest

from datasus_fetcher.renomeacoes import renomear


@pytest.mark.parametrize(
    ("antigo", "esperado"),
    [
        (
            "datasus/sinan-rota/2026/sinan-rota-preliminar_2026-br@20260430.dbc",
            "datasus/sinan-rota/2026/sinan-rota_2026-br_preliminar@20260430.dbc",
        ),
        (
            "datasus/sinan-src/2007/sinan-src-preliminar_2007-br@20230116.dbc",
            "datasus/sinan-src/2007/sinan-src_2007-br_preliminar@20230116.dbc",
        ),
        (
            "datasus/sim-do-cid10/2026/sim-do-cid10-preliminar_2026-ac.dbf",
            "datasus/sim-do-cid10/2026/sim-do-cid10_2026-ac_preliminar.dbf",
        ),
    ],
)
def test_renomear_e_idempotente(antigo: str, esperado: str) -> None:
    assert renomear(antigo) == esperado
    assert renomear(esperado) is None


@pytest.mark.parametrize(
    "caminho",
    [
        "datasus/sih-rd/202401/sih-rd_202401-ac@20240301.dbc",
        "datasus/sinan-rota/2026/sinan-rota_2026-br_preliminar@20260430.dbc",
        "outra/sinan-rota/2026/sinan-rota-preliminar_2026-br@20260430.dbc",
    ],
)
def test_caminhos_inalterados_retornam_none(caminho: str) -> None:
    assert renomear(caminho) is None


@pytest.mark.parametrize(
    "invalido",
    [
        "datasus/sinan-deng/2026/sinan-rota-preliminar_2026-br@20260430.dbc",
        "datasus/sinan-rota/2026/sinan-rota-preliminar_bad.txt",
    ],
)
def test_caminho_invalido_levanta_erro(invalido: str) -> None:
    with pytest.raises(ValueError):
        renomear(invalido)
