"""Regra de renomeação do bruto do DATASUS (``quantilica.renomeacoes``).

Move os arquivos preliminares de ``<pasta>-preliminar_<token>`` para
``<pasta>_<token>_preliminar``, colocando o marcador preliminar no campo ``slug``
do nome canônico:

- ``datasus/sinan-rota/2026/sinan-rota-preliminar_2026-br@20260430.dbc`` ->
  ``datasus/sinan-rota/2026/sinan-rota_2026-br_preliminar@20260430.dbc``

Caminhos já no formato novo, arquivos definitivos e outras fontes devolvem
``None`` (idempotente). Um caminho com ``-preliminar`` fora do padrão levanta
``ValueError``.
"""

from __future__ import annotations

import re

SOURCE_ID = "datasus"

_PRELIMINAR_LEGADO = re.compile(
    r"^(?P<ds>[a-z0-9-]+)-preliminar_(?P<token>[a-z0-9-]+)"
    r"(?P<carimbo>@\d{8}(?:T\d{6})?)?\.(?P<ext>dbc|dbf)$",
    re.IGNORECASE,
)


def renomear(caminho: str) -> str | None:
    """Caminho novo do arquivo preliminar do DATASUS, ou ``None`` se não muda.

    Args:
        caminho: ``original_path`` relativo à raiz do bruto, por exemplo
            ``datasus/sinan-rota/2026/sinan-rota-preliminar_2026-br@20260430.dbc``.

    Raises:
        ValueError: O nome contém ``-preliminar_`` mas não corresponde à pasta
            do dataset ou ao padrão esperado.
    """
    partes = caminho.split("/")
    if len(partes) < 3 or partes[0] != SOURCE_ID:
        return None
    nome = partes[-1]
    if "-preliminar_" not in nome.lower():
        return None
    pasta = partes[1].lower()
    achado = _PRELIMINAR_LEGADO.match(nome)
    if achado is None or achado["ds"].lower() != pasta:
        raise ValueError(
            f"Caminho preliminar fora do padrão em {pasta}/: {'/'.join(partes[1:])!r}"
        )
    token = achado["token"].lower()
    carimbo = achado["carimbo"] or ""
    ext = achado["ext"].lower()
    sub = "/".join(partes[1:-1])
    return f"{SOURCE_ID}/{sub}/{pasta}_{token}_preliminar{carimbo}.{ext}"
