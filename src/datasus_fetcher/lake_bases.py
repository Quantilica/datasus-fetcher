"""Bases auxiliares do DATASUS distribuídas em ZIP, para o lake.

- ``base-populacional-ibge-pop*``: um DBF de população por ano (``ano=``, com ``uf``);
  de cada ZIP só a versão vigente (``@AAAAMMDD`` mais novo) vale.
- ``base-territorial``: tabelas de referência (``tb_municip``, ``rl_municip_*``...);
  só o ZIP mais recente vale, e cada tabela vira o dataset
  ``base-territorial-<tabela>``.
- ``base-territorial-conversao``: arquivos ``.cnv`` do TabWin (categorias e os
  códigos de cada uma), uma linha por código, com a UF numa coluna; só a versão
  vigente de cada ZIP vale.

Os mapas (``base-territorial-mapas``, ``.MAP``) são polígonos e ficam fora.

A base territorial é uma coleção: o ZIP é um arquivo bruto com várias tabelas, e
cada tabela é um dataset do lake. As 22 tabelas que o conversor conhece estão em
``TERRITORIAL_TABLES``; uma tabela fora da lista é erro de conversão (variante do
ZIP não prevista), e não um dataset novo sem página.
"""

from __future__ import annotations

import re
import tempfile
import zipfile
from collections.abc import Callable
from pathlib import Path
from typing import Any, cast

import polars as pl
from quantilica.analytics.lake import LakeWriter
from quantilica.core.lake import (
    SCHEMA_VERSION,
    DatasetDescriptor,
    partition_types_for,
    select_current,
)

from datasus_fetcher import __version__, reader
from datasus_fetcher.lake_contratos import contrato

SOURCE_ID = "datasus"
POPULACIONAL = "base-populacional-ibge-"
TERRITORIAL = "base-territorial"
CONVERSAO = "base-territorial-conversao"
MAPAS = "base-territorial-mapas"
#: Nome conformado da coluna de membro com a UF do arquivo de origem (datasets tipados).
MEMBER_UF_TYPED = "sigla_uf_arquivo"

#: Tabelas do ZIP da base territorial que o conversor grava (nome do arquivo, sem
#: extensão). Lista fixa: não vem do disco nem do ZIP. Cada tabela é o dataset
#: ``base-territorial-<tabela>``, com ``_`` trocado por ``-``.
TERRITORIAL_TABLES: tuple[str, ...] = (
    "rl_municip_divadm",
    "rl_municip_dsei",
    "rl_municip_macsaud",
    "rl_municip_micibge",
    "rl_municip_pndr",
    "rl_municip_regmetr",
    "rl_municip_regsaud",
    "rl_municip_terrcid",
    "rl_regsaud_macsaud",
    "tb_divadm",
    "tb_divadmant",
    "tb_dsei",
    "tb_macsaud",
    "tb_micibge",
    "tb_mis",
    "tb_municip",
    "tb_pndr",
    "tb_regiao",
    "tb_regmetr",
    "tb_regsaud",
    "tb_terrcid",
    "tb_uf",
)

#: Ids declarados no lugar de ``base-territorial`` (que não é gravado): um por tabela.
TERRITORIAL_DATASETS: tuple[str, ...] = tuple(
    f"{TERRITORIAL}-{table.replace('_', '-')}" for table in TERRITORIAL_TABLES
)

#: Coletados e declarados em ``meta.datasets``, mas que o conversor não grava:
#: ``base-territorial`` (a coleção, cujas tabelas são os ``TERRITORIAL_DATASETS``) e
#: os mapas (polígonos ``.MAP``, só no bruto).
NOT_WRITTEN: frozenset[str] = frozenset({TERRITORIAL, MAPAS})

_UF = re.compile(r"_(?P<uf>[a-z]{2})@", re.IGNORECASE)
_STAMP = re.compile(r"@(?P<stamp>\d{8})(?:T(?P<hora>\d{6}))?")
# Linha de um .cnv: sequência nas 7 primeiras colunas (às vezes precedida de um
# marcador de subtotal, "  1   2"), descrição e, no fim, os códigos de tamanho L
# (do cabeçalho "<categorias> <L>"), com vírgulas e faixas "a-b".
_CNV_HEAD = re.compile(r"^\s*[A-Za-z]?\s*\d+\s+(?P<size>\d+)")
# Layout com subtotal: "      1      3     ..... RIO BRANCO" (a sequência vem
# antes dos pontos de indentação).
_CNV_SEQ_BEFORE_DOTS = re.compile(r"^\s*(?P<seq>\d+)\s+(?=\.)")
_MAX_RANGE = 100_000


def group_partitions(
    dataset_id: str,
    keys: list[str],
    values: dict[str, str],
    *,
    member_name: str | None = None,
) -> tuple[list[str], dict[str, str], dict[str, str], str]:
    """Split ``uf`` out of the partitions: it becomes a column of the period's file.

    Returns:
        Partition keys and values without ``uf``, the member columns
        (``{"sigla_uf_arquivo": "sp"}`` when typed, ``{"uf": "sp"}`` otherwise)
        and the period's file key (``sih-rd_202001``).
    """
    col_name = member_name or (
        MEMBER_UF_TYPED if contrato(dataset_id) is not None else "uf"
    )
    member = {col_name: values["uf"]} if "uf" in values else {}
    keys = [k for k in keys if k != "uf"]
    values = {k: v for k, v in values.items() if k != "uf"}
    group = "_".join([dataset_id, "".join(values.values())]) if values else dataset_id
    return keys, values, member, group


def is_base_zip(dataset_id: str | None) -> bool:
    """Se o ZIP pertence a uma das bases tratadas aqui."""
    if not dataset_id:
        return False
    return dataset_id.startswith(POPULACIONAL) or dataset_id in (TERRITORIAL, CONVERSAO)


def expand_codes(field: str) -> list[str]:
    """Códigos de uma linha ``.cnv``: ``"120001,120005-120007"`` vira cinco códigos.

    Faixas entre números do mesmo tamanho são expandidas com zeros à esquerda;
    o resto fica como veio.
    """
    codes: list[str] = []
    for token in filter(None, field.split(",")):
        start, sep, end = token.partition("-")
        if (
            sep
            and start.isdigit()
            and end.isdigit()
            and len(start) == len(end)
            and 0 <= int(end) - int(start) <= _MAX_RANGE
        ):
            codes.extend(
                str(n).zfill(len(start)) for n in range(int(start), int(end) + 1)
            )
        else:
            codes.append(token)
    return codes


def read_cnv(text: str, table: str) -> pl.DataFrame:
    """Linhas de um arquivo de conversão do TabWin, uma por código.

    Linhas sem códigos no fim (títulos de grupo) ficam de fora.
    """
    rows: dict[str, list[Any]] = {
        "tabela": [],
        "sequencia": [],
        "nivel": [],
        "descricao": [],
        "codigo": [],
    }
    lines = text.splitlines()
    head = _CNV_HEAD.match(lines[0]) if lines else None
    if head is None:
        raise ValueError(f"{table}: cabeçalho .cnv inválido")
    size = int(head["size"])
    tail = re.compile(
        rf"^(?P<desc>.*?)\s+(?P<codes>\d{{{size}}}(?:[-,]\d{{{size}}})*)\s*$"
    )
    for line in lines[1:]:
        numbers = line[:7].split()
        rest = line[7:]
        inner = _CNV_SEQ_BEFORE_DOTS.match(rest)
        if inner is not None:
            numbers, rest = [inner["seq"]], rest[inner.end() :]
        match = tail.match(rest)
        if not numbers or not numbers[-1].isdigit() or match is None:
            continue
        desc = match["desc"].strip()
        stripped = desc.lstrip(".")
        for code in expand_codes(match["codes"]):
            rows["tabela"].append(table)
            rows["sequencia"].append(int(numbers[-1]))
            rows["nivel"].append((len(desc) - len(stripped)) // 4)
            rows["descricao"].append(stripped.strip())
            rows["codigo"].append(code)
    return pl.DataFrame(
        rows,
        schema={
            "tabela": pl.String,
            "sequencia": pl.Int64,
            "nivel": pl.Int64,
            "descricao": pl.String,
            "codigo": pl.String,
        },
    )


def _stamp(path: Path) -> str:
    match = _STAMP.search(path.name)
    return f"{match['stamp']}{match['hora'] or '000000'}" if match else ""


def latest_territorial(zips: list[tuple[Path, str, Any]]) -> Path | None:
    """O ZIP da base territorial que vale: o de carimbo mais recente.

    Args:
        zips: ``(caminho, dataset, ...)`` dos ZIPs das bases; só os de
            ``base-territorial`` entram na escolha.

    Returns:
        Path | None: O ZIP mais recente, ou None se não há base territorial.
    """
    territorial = [z for z in zips if z[1] == TERRITORIAL]
    latest = max(territorial, key=lambda z: _stamp(z[0]), default=None)
    return latest[0] if latest else None


def current_zips(zips: list[tuple[Path, str, Any]]) -> set[Path]:
    """Os ZIPs das bases que valem: o resto é versão anterior (``superado``).

    O bruto guarda cada versão carimbada (``X@20261015.zip``, ``X@20261101.zip``) e
    todas mapeiam para o mesmo membro do lake. Na população e na conversão vale a
    mais nova de cada arquivo (``select_current``: mesma pasta e mesmo nome sem o
    carimbo). A base territorial muda de nome a cada edição
    (``..._jan24@...``, ``..._jan25@...``), então só vale o ZIP de carimbo mais
    recente de todos (:func:`latest_territorial`).
    """
    others = [z[0] for z in zips if z[1] != TERRITORIAL]
    # ``select_current`` devolve o mesmo tipo que recebe; o TypeVar restrito a
    # ``PurePath`` faz o pyright ler ``PurePath``.
    keep = set(cast("list[Path]", select_current(others)))
    latest = latest_territorial(zips)
    if latest is not None:
        keep.add(latest)
    return keep


def territorial_request(datasets: set[str] | None) -> set[str] | None:
    """Os datasets de tabela pedidos, quando o pedido não inclui a coleção inteira.

    O ZIP da base territorial entra como ``base-territorial`` no roteamento do bruto,
    mas o lake só conhece os ids das tabelas. Pedir ``base-territorial`` (a pasta do
    bruto) ou não filtrar converte todas as tabelas; pedir ids de tabela converte só
    esses.

    Args:
        datasets: Os ids pedidos a ``convert``, ou None para todos.

    Returns:
        set[str] | None: Os ids de tabela a gravar, ou None para todas as tabelas.
    """
    if datasets is None or TERRITORIAL in datasets:
        return None
    return datasets & set(TERRITORIAL_DATASETS)


def wants_zip(dataset_id: str, datasets: set[str] | None) -> bool:
    """Se o pedido de ``convert`` inclui o ZIP de uma base auxiliar.

    Args:
        dataset_id: O dataset roteado do ZIP (``base-territorial``, ``...-conversao``).
        datasets: Os ids pedidos a ``convert``, ou None para todos.
    """
    if datasets is None or dataset_id in datasets:
        return True
    return dataset_id == TERRITORIAL and bool(datasets & set(TERRITORIAL_DATASETS))


def convert_base_zips(
    zips: list[tuple[Path, str, dict[str, Any]]],
    writer_for: Callable[[str, list[str]], LakeWriter],
    result: Any,
    territorial_only: set[str] | None = None,
) -> None:
    """Converte os ZIPs das bases auxiliares.

    Args:
        zips: ``(caminho, dataset, partições)`` de cada ZIP.
        writer_for: Devolve o ``LakeWriter`` de um dataset com as chaves dadas.
        result: ``ConvertResult`` do conversor (contagens e erros).
        territorial_only: Ids de tabela da base territorial a gravar (de
            :func:`territorial_request`); None grava todas.
    """
    converter = f"datasus-fetcher {__version__}"
    vigentes = current_zips(zips)
    for path, dataset_id, partitions in zips:
        if path not in vigentes:
            result.skipped += 1  # versão anterior do mesmo bruto: nem é aberta
            continue
        try:
            if dataset_id.startswith(POPULACIONAL):
                _populacional(
                    path, dataset_id, partitions, writer_for, result, converter
                )
            elif dataset_id == CONVERSAO:
                _conversao(path, writer_for, result, converter)
            elif dataset_id == TERRITORIAL:
                _territorial(path, writer_for, result, converter, territorial_only)
        except Exception as exc:  # noqa: BLE001 - registra e segue
            message = str(exc).strip()
            detail = (
                message
                if "falha de cast" in message.lower()
                else (message.splitlines()[0] if message else repr(exc))
            )
            result.errors.append(f"{path.name}: {detail}")


def _count(written: Any, result: Any) -> None:
    if written.status == "skipped":
        result.skipped += 1
    else:
        result.converted += 1


def _populacional(path, dataset_id, partitions, writer_for, result, converter):
    keys, partitions, member, group = group_partitions(
        dataset_id, list(partitions), partitions
    )
    writer = writer_for(dataset_id, keys)
    contract = contrato(dataset_id)
    if writer.is_current_member(
        path, group_key=group, partitions=partitions, contract=contract
    ):
        result.skipped += 1
        return
    with zipfile.ZipFile(path) as archive, tempfile.TemporaryDirectory() as tmp:
        # Até 2024 o ZIP traz o .dbf; o de 2025 traz o .dbc (POPTBR25.dbc).
        inner = next(
            (n for n in archive.namelist() if n.lower().endswith((".dbf", ".dbc"))),
            None,
        )
        if inner is None:
            raise ValueError("ZIP sem .dbf nem .dbc")
        dbf = Path(archive.extract(inner, tmp))
        if dbf.suffix.lower() == ".dbc":
            dbf = reader.decompress_dbc(dbf, dbf.with_suffix(".dbf"))
        df = reader.read_dbf(
            dbf,
            transform=lambda f: reader.wrangle_datasus(
                f, dataset=dataset_id, lowercase=True
            ),
        )
    if contract is not None and member:
        df = df.with_columns(
            *(pl.lit(v, dtype=pl.String).alias(k) for k, v in member.items())
        )
    _count(
        writer.write_member(
            df,
            path,
            group_key=group,
            partitions=partitions,
            member_columns=member,
            converter=converter,
            contract=contract,
        ),
        result,
    )


def _conversao(path, writer_for, result, converter):
    match = _UF.search(path.name)
    keys, partitions, member, group = group_partitions(
        CONVERSAO, ["uf"] if match else [], {"uf": match["uf"].lower()} if match else {}
    )
    writer = writer_for(CONVERSAO, keys)
    contract = contrato(CONVERSAO)
    if writer.is_current_member(
        path, group_key=group, partitions=partitions, contract=contract
    ):
        result.skipped += 1
        return
    frames = []
    with zipfile.ZipFile(path) as archive:
        for name in sorted(archive.namelist()):
            if not name.lower().endswith(".cnv"):
                continue
            text = archive.read(name).decode("latin-1")
            frames.append(read_cnv(text, Path(name).stem.lower()))
    if not frames:
        raise ValueError("ZIP sem .cnv")
    df = pl.concat(frames)
    if contract is not None and member:
        df = df.with_columns(
            *(pl.lit(v, dtype=pl.String).alias(k) for k, v in member.items())
        )
    _count(
        writer.write_member(
            df,
            path,
            group_key=group,
            partitions=partitions,
            member_columns=member,
            converter=converter,
            contract=contract,
        ),
        result,
    )


def _dataset_da_tabela(stem: str) -> str:
    return f"{TERRITORIAL}-{stem.replace('_', '-')}"


def _territorial_current(path: Path, writer_for, only: set[str] | None = None) -> int:
    """Quantas tabelas do ZIP já estão no lake com o ``sha256`` atual; 0 se não há pulo.

    As tabelas só são conhecidas com o ZIP aberto, e abri-lo custa caro no bruto em
    disco lento. Então a decisão vem dos rodapés do lake: cada tabela convertida é
    um dataset ``base-territorial-<tabela>`` cujo Parquet cita o ZIP como origem e
    declara (``origin_outputs``) a lista de todas as tabelas do ZIP. O ZIP está em
    dia quando as declarações que o citam com o ``sha256`` atual são a mesma lista e
    cada tabela da lista tem o seu Parquet em dia. Uma tabela que falta (conversão
    interrompida ou que falhou), um lake gravado sem a declaração, um ZIP alterado
    ou novo mandam abrir o ZIP.

    Com ``only`` (pedido de algumas tabelas), só elas precisam estar em dia, e a
    contagem é a delas.
    """
    root = writer_for(TERRITORIAL_DATASETS[0], []).dataset_dir.parent
    if not root.is_dir():
        return 0
    declaracoes: set[tuple[str, ...]] = set()
    for directory in sorted(root.iterdir()):
        if not directory.is_dir() or directory.name not in TERRITORIAL_DATASETS:
            continue
        declarada = writer_for(directory.name, []).origin_outputs(path)
        if declarada is not None:
            declaracoes.add(tuple(declarada))
    if len(declaracoes) != 1:
        return 0
    tabelas = next(iter(declaracoes))
    pedidas = [s for s in tabelas if only is None or _dataset_da_tabela(s) in only]
    for stem in pedidas:
        dataset_id = _dataset_da_tabela(stem)
        writer = writer_for(dataset_id, [])
        if not writer.is_current(
            path,
            file_key_name=stem,
            origin_outputs=tabelas,
            contract=contrato(dataset_id),
        ):
            return 0
    return len(pedidas)


def _territorial(path, writer_for, result, converter, only=None):
    # Com tudo em dia o ZIP nem é aberto (``force`` faz o teste dar falso).
    if (em_dia := _territorial_current(path, writer_for, only)) > 0:
        result.skipped += em_dia
        return
    with zipfile.ZipFile(path) as archive, tempfile.TemporaryDirectory() as tmp:
        tables: dict[str, str] = {}
        for name in archive.namelist():
            stem, suffix = Path(name).stem.lower(), Path(name).suffix.lower()
            if "_layout" in stem or suffix not in (".dbf", ".csv"):
                continue
            # O DBF tem os tipos declarados; o CSV só quando não há DBF.
            if suffix == ".dbf" or stem not in tables:
                tables[stem] = name
        # Tabela fora da lista fixa: variante do ZIP não prevista. Nada é gravado
        # (nem as tabelas conhecidas), para o lake não ficar com a coleção pela metade.
        imprevistas = sorted(set(tables) - set(TERRITORIAL_TABLES))
        if imprevistas:
            raise ValueError(
                "ZIP da base territorial com tabela fora das previstas: "
                + ", ".join(imprevistas)
            )
        # Todas as tabelas do ZIP, conhecidas antes da primeira gravação: cada
        # Parquet declara a lista inteira, e uma conversão interrompida deixa
        # tabelas citadas que não existem (o ZIP é reaberto na rodada seguinte).
        declaradas = sorted(tables)
        for stem, name in sorted(tables.items()):
            dataset_id = _dataset_da_tabela(stem)
            if only is not None and dataset_id not in only:
                continue
            writer = writer_for(dataset_id, [])
            local = Path(archive.extract(name, tmp))
            if local.suffix.lower() == ".dbf":
                df = reader.read_dbf(
                    local,
                    transform=lambda f: reader.wrangle_datasus(f, lowercase=True),
                )
            else:
                df = pl.read_csv(
                    local, separator=";", encoding="latin-1", infer_schema_length=0
                )
            written = writer.write_polars(
                df,
                path,
                file_key_name=stem,
                contract=contrato(dataset_id),
                converter=converter,
                origin_outputs=declaradas,
            )
            _count(written, result)


def descriptor(dataset_id: str, keys: list[str]) -> DatasetDescriptor:
    """Descritor de um dataset das bases auxiliares."""
    contract = contrato(dataset_id)
    typed = contract is not None and contract.conformado
    return DatasetDescriptor(
        source_id=SOURCE_ID,
        dataset_id=dataset_id,
        alias=dataset_id,
        partition_keys=keys,
        partition_types=partition_types_for(keys),
        contract_id=contract.dataset_id if typed else None,
        contract_version=contract.version if typed else None,
        schema_version=SCHEMA_VERSION if typed else None,
    )
