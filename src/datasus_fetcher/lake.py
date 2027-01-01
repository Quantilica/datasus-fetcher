"""Convert raw DATASUS microdata (DBC/DBF) into the Hive-partitioned lake.

Each raw DBC/DBF lands in
``<lake>/datasus/<dataset_id>/[ano=<ano>/][mes=<mes>/]<dataset_id>_<ano><mes>.parquet``

The DATASUS publishes one file per state and period, most of them tiny: the files
of a period share one Parquet, with the state as the ``uf`` column (the rows are
sorted by it) and the raw file's key in ``_origem``.
as ``<file_key>.parquet``. Columns are cleaned and normalized with lowercase names,
while partition columns are encoded in directory structure according to the Hive
partitioning contract.
"""

from __future__ import annotations

import itertools
import json
import logging
import os
import tempfile
from collections.abc import Callable
from contextlib import ExitStack
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING, Any

try:
    import polars as pl
    from quantilica.analytics.lake import (
        LAKE_SCRATCH_ENV,
        ORIGIN_COLUMN,
        GroupMember,
        LakeError,
        LakeWriter,
    )
    from quantilica.core.lake import (
        SCHEMA_VERSION,
        DatasetDescriptor,
        file_key,
        partition_dir,
        partition_types_for,
        select_current,
    )
except ImportError as exc:
    raise ImportError(
        "datasus_fetcher.lake requer o extra 'analysis': "
        "uv add 'datasus-fetcher[analysis]' "
        "--index https://index.quantilica.com/simple/"
    ) from exc

from datasus_fetcher import (
    __version__,
    _decode_pool,
    lake_bases,
    lake_dominios,
    meta,
    reader,  # noqa: F401  (``lake.reader`` is part of what the tests patch)
)
from datasus_fetcher.lake_contratos import (
    conform_staged_parquet,
    contrato,
    contrato_do_arquivo,
)
from datasus_fetcher.wrangling import parse_filename_metadata

if TYPE_CHECKING:
    from quantilica.core.lake import Planned

logger = logging.getLogger(__name__)

# The writer's refusals for members whose columns or types differ all point to
# its ``schema`` argument; the other ``LakeError`` (rows that do not add up, a
# file that is not the group) are not a reason to rewrite the period.
_SCHEMA_HINT = "`schema`"
# What the writer says when a declared type cannot hold the members' values.
_LOSSY_HINT = "loses information"

SOURCE_ID = "datasus"

# Revisão da saída do conversor, por dataset, gravada em cada Parquet do dataset
# (``quantilica.converter_revision``). Sobe quando a saída muda para o mesmo bruto (a
# decodificação do texto, uma regra de coluna) e só nos datasets que a mudança atinge.
# Os writers pedem ``if_converter_older``: o build seguinte reconverte sozinho, sem
# ``--force``, o que foi gravado com revisão menor (sem revisão no rodapé vale 0), e só
# isso. Dataset fora do mapa não declara revisão: nada o reabre por causa disso.
#
#   1: o texto passa a ser decodificado pela página de código do byte 29 do cabeçalho
#      (cp850, cp1252) ou latin1, com o UTF-8 por valor; antes, o ``U+FFFD`` e o
#      cirílico do ``fastdbf`` (que lia pelo byte 29, sem conferir) ficavam no lugar dos
#      acentos. Atinge os datasets de ``DATASETS_REVISAO_1``, que o lake publicou
#      antes da correção.
#   2: a UF sem registros, que o DATASUS publica dentro de períodos de várias UFs, saía
#      do leitor com as colunas em maiúsculas e a ``_deleted``, e os períodos gravados
#      assim ficaram com essas colunas a mais. Atinge os datasets de
#      ``DATASETS_REVISAO_2``: três ``sinan-*`` que a revisão 1 dá por em dia, mesmo com
#      o defeito, e quatro que não declaravam revisão (valem 0). Ficam de fora
#      ``resp`` e ``sih-rj`` (seguem na 1: os períodos com o defeito valem 0 e ela já os
#      reabre) e ``sih-sp``, ``sia-pa`` e ``siscolo-cc``, fora do mapa por dataset de
#      propósito (reconverter o dataset inteiro leva de 2 h a 34 h para consertar poucos
#      períodos): os períodos deles com o defeito estão em ``REVISAO_POR_PERIODO``.
#
#   1 de ``DATASETS_REVISAO_IDADE`` (``cih-cr`` e ``ciha``): a quantidade em dias ou
#      meses e a idade a partir de 100 anos, que a fonte trunca, passaram a nulas
#      (``idade._IDADE_TRUNCADA``). A assinatura do contrato não mudou, e sem a revisão
#      o build dava os dois por em dia, com a idade errada.
#
#   ``REVISAO_DOS_DOMINIOS``, dos ``dominio-*``: o ZIP e o contrato não mudam quando
#      mudam o leitor de ``.cnv`` ou as listas de ``dominios/``; suba-a junto
#      (``tests/test_lake_dominios.py`` confere o hash das listas). 2: ``versao`` saiu
#      do ``dominio-comum`` (SIM e SINASC têm tabelas diferentes). 3: saiu do
#      ``s_cid`` do SIA o "CID NÇO IDENTIFICADO" dos códigos em formato de CID e do "0".
#      4: tabelas próprias ``quantilica_*`` (``dominios/proprias.toml``).
#      5: ``quantilica_saidaperm`` (motivo de saída do SIH de 2008 a 2010).
#
#   ``REVISAO_POR_DOMINIO``: quando só um ``dominio-*`` muda, para não reconverter os
#   demais. Cada marca é maior que ``REVISAO_DOS_DOMINIOS``; ao subir a global, pule
#   para acima da maior marca e apague as entradas (o teste do mapa exige).
#      6 em ``dominio-cih``: ``quantilica_saidaperm`` do CIH.
#
# Atenção: subir a revisão de um dataset reconverte tudo dele no build seguinte.
DATASETS_REVISAO_1: frozenset[str] = frozenset(
    {
        "cnes-sr",
        "cnes-st",
        "sih-rd",
        "sih-rj",
        "sia-ab",
        "sia-aq",
        "sia-atd",
        "sinasc-dn",
        "sim-do-cid09",
        "sim-do-cid10",
        "sim-doext-cid10",
        "sim-dofet-cid10",
        "sim-doinf-cid10",
        "resp",
    }
    | {dataset for dataset in meta.datasets if dataset.startswith("sinan-")}
)
DATASETS_REVISAO_2: frozenset[str] = frozenset(
    {
        "cnes-ee",
        "sinan-cole",
        "sinan-pest",
        "sinan-tetn",
        "siscolo-hc",
        "sismama-cm",
        "sismama-hm",
    }
)
DATASETS_REVISAO_IDADE: frozenset[str] = frozenset({"cih-cr", "ciha"})
REVISAO_DOS_DOMINIOS = 5
REVISAO_POR_DOMINIO: dict[str, int] = {"dominio-cih": 6}
REVISAO_DO_CONVERSOR: dict[str, int] = {
    **dict.fromkeys(lake_dominios.DATASETS_DE_PACOTE, REVISAO_DOS_DOMINIOS),
    **REVISAO_POR_DOMINIO,
    **{dataset: 1 for dataset in sorted(DATASETS_REVISAO_1)},
    **{dataset: 1 for dataset in sorted(DATASETS_REVISAO_IDADE)},
    # depois da 1: o dataset que está nas duas fica com a 2
    **{dataset: 2 for dataset in sorted(DATASETS_REVISAO_2)},
}

# Revisão do conversor por PERÍODO, para regravar só alguns períodos de um dataset cuja
# reconversão inteira custa horas e que por isso fica fora de ``REVISAO_DO_CONVERSOR``.
# ``{dataset: {período: revisão}}``, com o período pela chave do Parquet dele
# (``<dataset>_<AAAAMM>``, o ``quantilica.file_key`` do rodapé). O período marcado vale
# a maior entre a revisão do dataset e a marcada (``revisao_do_periodo``): o build
# seguinte, sem ``--force``, regrava o que foi gravado com revisão menor (sem revisão no
# rodapé vale 0), carimba cada membro e o rodapé e dá o período por em dia; os demais
# períodos do dataset não mudam. Só entra aqui o período com o bruto de TODOS os
# membros listados no rodapé: o membro sem bruto não é regravado (``prune=False`` o
# mantém como estava, com o defeito) e o período seria carimbado mesmo assim. Quando a
# revisão do dataset alcançar a marcada, a marca deixa de valer e sai daqui (o teste do
# mapa exige).
#
#   2: a UF sem registros (a revisão 2 acima) em quinze períodos publicados com o
#      defeito: ``sih-sp`` 2007/10 (membro vazio ``ap``) e 2009/09 (``ac``), ``sia-pa``
#      2004/09 (``ma``) e doze de ``siscolo-cc``.
#   3: ``sia-pa`` de janeiro a julho de 2008, em que a idade ``000`` é "não informada" e
#      saía como zero ano (``idade._PA_ZERO_IGNORADO``).
REVISAO_POR_PERIODO: dict[str, dict[str, int]] = {
    "sih-sp": {
        "sih-sp_200710": 2,
        "sih-sp_200909": 2,
    },
    "sia-pa": {
        "sia-pa_200409": 2,
        "sia-pa_200801": 3,
        "sia-pa_200802": 3,
        "sia-pa_200803": 3,
        "sia-pa_200804": 3,
        "sia-pa_200805": 3,
        "sia-pa_200806": 3,
        "sia-pa_200807": 3,
    },
    "siscolo-cc": {
        "siscolo-cc_200703": 2,
        "siscolo-cc_200705": 2,
        "siscolo-cc_200706": 2,
        "siscolo-cc_200801": 2,
        "siscolo-cc_200803": 2,
        "siscolo-cc_200804": 2,
        "siscolo-cc_200811": 2,
        "siscolo-cc_201408": 2,
        "siscolo-cc_201412": 2,
        "siscolo-cc_201501": 2,
        "siscolo-cc_201502": 2,
        "siscolo-cc_201504": 2,
    },
}


def revisao_do_periodo(dataset_id: str, group: str) -> int | None:
    """Revisão do conversor de um período: a do dataset, ou a marcada se for maior.

    ``group`` é a chave do Parquet do período (``sih-sp_200909``). Sem marca, vale a
    revisão do dataset (``None`` se ele não declara nenhuma).
    """
    do_dataset = REVISAO_DO_CONVERSOR.get(dataset_id)
    marcada = REVISAO_POR_PERIODO.get(dataset_id, {}).get(group)
    if marcada is None:
        return do_dataset
    return max(do_dataset or 0, marcada)


def _novo_writer(
    dataset_dir: Path,
    descriptor: DatasetDescriptor,
    revisao: int | None,
    *,
    force: bool,
) -> LakeWriter:
    """``LakeWriter`` com a revisão do conversor já resolvida (``None``: nenhuma)."""
    return LakeWriter(
        dataset_dir,
        descriptor,
        force=force,
        converter_revision=revisao,
        if_converter_older=True,
    )


@dataclass
class ConvertResult:
    """Counts of a conversion run; ``errors`` holds one message per failure."""

    converted: int = 0
    skipped: int = 0
    errors: list[str] = field(default_factory=list)
    #: Períodos que o escritor recusou por esquema e foram regravados com a união dos
    #: tipos declarada (``schema``), em uma passada.
    fallbacks: int = 0


def resolve_dataset_id(path: Path, meta_dict: dict[str, Any]) -> str | None:
    """Resolve the canonical dataset identifier for a given file."""
    # 1. Parent directory is a known dataset
    if path.parent.name in meta.datasets:
        return path.parent.name

    # 2. Grandparent directory is a known dataset
    if path.parent.parent.name in meta.datasets:
        return path.parent.parent.name

    # 3. Parsed metadata dataset
    ds = meta_dict.get("dataset")
    if ds in meta.datasets:
        return ds

    # 4. Map sim-do -> sim-do-cid09 or sim-do-cid10
    if ds == "sim-do":
        ano = meta_dict.get("ano", 2000)
        return "sim-do-cid10" if ano >= 1996 else "sim-do-cid09"
    if ds == "sinasc":
        return "sinasc-dn"

    return ds


def route_file(path: Path) -> tuple[str | None, dict[str, Any]]:
    """Dataset e metadados de um arquivo bruto, pelo nome e pela pasta.

    É o roteamento único de :meth:`LakeConverter.convert` e
    :meth:`LakeConverter.inventory`.
    """
    meta_dict = parse_filename_metadata(path)
    return resolve_dataset_id(path, meta_dict), meta_dict


_PRELIMINAR = "_preliminar"


def _vigentes(tabulares: list[Path]) -> set[Path]:
    """Os brutos que valem: a versão mais nova de cada um, e o definitivo.

    O preliminar (``X_2025-ac_preliminar@d.dbc``) sai quando há o definitivo do mesmo
    período e UF na mesma pasta (``X_2025-ac@d.dbc``), qualquer que seja a data dos
    dois: são os mesmos registros, e guardar ambos conta cada um duas vezes.
    """

    def chave(path: Path) -> tuple[Path, str]:
        return path.parent, path.name.partition(".")[0].partition("@")[0].lower()

    atuais = set(select_current(tabulares))
    chaves = {chave(p) for p in atuais}
    return {
        p
        for p in atuais
        if not (nome := chave(p)[1]).endswith(_PRELIMINAR)
        or (p.parent, nome.removesuffix(_PRELIMINAR)) not in chaves
    }


def _is_sidecar(path: Path) -> bool:
    """Se o arquivo é sidecar de manifest ou resto ``.tmp``, não dado bruto."""
    return path.name.endswith((".manifest.json", ".tmp"))


def resolve_partitions(meta_dict: dict[str, Any]) -> tuple[list[str], dict[str, str]]:
    """Determine partition keys and their formatted values."""
    keys: list[str] = []
    values: dict[str, str] = {}

    if "uf" in meta_dict and meta_dict["uf"]:
        keys.append("uf")
        values["uf"] = str(meta_dict["uf"]).lower()

    if "ano" in meta_dict and meta_dict["ano"]:
        keys.append("ano")
        values["ano"] = f"{int(meta_dict['ano']):04d}"

    if "mes" in meta_dict and meta_dict["mes"]:
        keys.append("mes")
        values["mes"] = f"{int(meta_dict['mes']):02d}"

    return keys, values


@dataclass
class _Group:
    """Raw files that share one grouped Parquet (one dataset, one period)."""

    dataset_id: str
    group: str
    partitions: dict[str, str]
    writer: LakeWriter
    files: list[tuple[Path, dict[str, str]]] = field(default_factory=list)


class _MemberFailed(Exception):  # noqa: N818
    """A raw file of the group could not be decoded (carries the file)."""

    def __init__(self, path: Path, cause: BaseException) -> None:
        super().__init__(str(cause))
        self.path = path
        self.cause = cause


def _lossy_union_message(exc: BaseException, differing: dict[str, list[str]]) -> str:
    """The error of a period whose members' types cannot be united without loss."""
    columns = "; ".join(
        f"{column}: {' x '.join(kinds)}" for column, kinds in sorted(differing.items())
    )
    return (
        "união dos tipos dos membros perde informação, o período não foi gravado "
        f"({_first_line(exc)}). Colunas com tipos diferentes entre os membros: "
        f"{columns or 'nenhuma identificada'}. Os membros precisam do mesmo tipo "
        "nessas colunas (ou o tipo declarado deve caber nos valores)."
    )


def _error_detail(exc: BaseException) -> str:
    """Mensagem completa em falha de cast; primeira linha nos demais erros."""
    message = str(exc).strip()
    if "falha de cast" in message.lower():
        return message
    return message.splitlines()[0] if message else repr(exc)


def _first_line(exc: BaseException) -> str:
    message = str(exc).strip()
    return message.splitlines()[0] if message else repr(exc)


def _decode(path: Path, dataset_id: str) -> pl.DataFrame:
    """Rows of one raw DBC/DBF, cleaned and with lowercase column names."""
    return _decode_pool.decode_frame(path, dataset_id)


def _write_member(path: Path, dataset_id: str, out: Path) -> None:
    """Temporary Parquet of one raw DBC/DBF (cleaned rows), streamed if possible."""
    _decode_pool.write_member(path, dataset_id, out)


def _dbf_bytes(path: Path) -> int:
    """Size of the member's ``.dbf`` (0 if unreadable: decoding then says why)."""
    try:
        return _decode_pool.estimate_dbf_bytes(path)
    except OSError:
        return 0


def _piece_cells(path: Path) -> int:
    """Cells of the largest piece read at once (0 if the header says nothing)."""
    return _decode_pool.estimate_piece_cells(path)


class LakeConverter:
    """Converter registered under the ``quantilica.lake`` entry point."""

    source_id = SOURCE_ID

    def datasets(self) -> list[str]:
        """Dataset ids this converter writes to the lake.

        Os ids coletados que não são gravados com o próprio nome ficam de fora:
        ``base-territorial`` é uma coleção (entra pelas 22 tabelas,
        ``base-territorial-<tabela>``) e ``base-territorial-mapas`` só existe no bruto.
        Os ``dominio-*`` (tabelas auxiliares do TabWin e o vínculo coluna → domínio)
        não vêm de ``meta.datasets``: são declarados por ``lake_dominios``.
        """
        written = set(meta.datasets) - lake_bases.NOT_WRITTEN
        return sorted(
            written | set(lake_bases.TERRITORIAL_DATASETS) | set(lake_dominios.DATASETS)
        )

    def convert(
        self,
        input_dir: Path,
        lake_dir: Path,
        *,
        datasets: list[str] | None = None,
        force: bool = False,
    ) -> ConvertResult:
        """Convert raw DBC and DBF files into ``lake_dir``.

        Args:
            input_dir: Root directory containing raw DATASUS files.
            lake_dir: Root of the lake.
            datasets: Optional list of dataset ids to convert; None converts all.
            force: Reconvert even if sha256 already matches in the lake.

        Returns:
            ConvertResult: Files converted, skipped, and error messages.
        """
        input_dir = Path(input_dir)
        lake_dir = Path(lake_dir)
        result = ConvertResult()
        if input_dir.is_file():
            files = [input_dir] if input_dir.suffix.lower() in {".dbc", ".dbf"} else []
        elif input_dir.is_dir():
            files = sorted(
                p
                for p in input_dir.rglob("*")
                if p.is_file() and p.suffix.lower() in {".dbc", ".dbf", ".zip"}
            )
        else:
            result.errors.append(f"arquivo ou diretório '{input_dir}' não existe")
            return result

        # Duas versões do mesmo bruto na pasta (``X@d1.dbc`` e ``X@d2.dbc``) têm a
        # mesma chave de membro: vale a mais nova e a antiga nem é decodificada. O
        # preliminar que já tem definitivo também fica de fora.
        superadas: list[Path] = []
        if input_dir.is_dir():
            tabular = [p for p in files if p.suffix.lower() in {".dbc", ".dbf"}]
            current = _vigentes(tabular)
            # Conjunto, não lista: a pasta tem centenas de milhares de brutos e a
            # busca linear fazia esta linha custar O(n²) (uma hora por dataset).
            tabulares = set(tabular)
            superadas = [p for p in tabular if p not in current]
            files = [p for p in files if p not in tabulares or p in current]

        allowed = set(datasets) if datasets else None
        # Versão anterior de um bruto dos datasets pedidos: pulada, e contada.
        for path in superadas:
            dataset_id, _ = route_file(path)
            if dataset_id and (allowed is None or dataset_id in allowed):
                result.skipped += 1
        # Um escritor por dataset e revisão do conversor (ver ``REVISAO_POR_PERIODO``);
        # os das bases auxiliares, um por dataset e partições, ficam à parte.
        writers: dict[tuple[str, int | None], LakeWriter] = {}
        bases: dict[str, LakeWriter] = {}
        groups: dict[tuple, _Group] = {}
        base_zips: list[tuple[Path, str, dict[str, Any]]] = []
        dominio_zips: list[Path] = []

        for path in files:
            if lake_dominios.is_dominio_zip(path):
                dominio_zips.append(path)
                continue
            dataset_id, meta_dict = route_file(path)
            if path.suffix.lower() == ".zip":
                # Só as bases auxiliares vêm em ZIP; os demais (mapas) ficam fora.
                if (
                    dataset_id
                    and lake_bases.is_base_zip(dataset_id)
                    and lake_bases.wants_zip(dataset_id, allowed)
                ):
                    base_zips.append(
                        (path, dataset_id, resolve_partitions(meta_dict)[1])
                    )
                continue
            if not dataset_id:
                result.errors.append(
                    f"{path.name}: não foi possível identificar dataset"
                )
                continue

            if allowed is not None and dataset_id not in allowed:
                continue

            partition_keys, partition_values, member, group = (
                lake_bases.group_partitions(dataset_id, *resolve_partitions(meta_dict))
            )

            # O período de ``REVISAO_POR_PERIODO`` tem o escritor da revisão dele, na
            # mesma pasta e com o mesmo descritor; os demais períodos do dataset
            # ficam com o escritor da revisão do dataset.
            revisao = revisao_do_periodo(dataset_id, group)
            writer_key = (dataset_id, revisao)
            if writer_key not in writers:
                contract = contrato(dataset_id)
                typed = contract is not None and contract.conformado
                writers[writer_key] = _novo_writer(
                    lake_dir / SOURCE_ID / dataset_id,
                    DatasetDescriptor(
                        source_id=SOURCE_ID,
                        dataset_id=dataset_id,
                        alias=dataset_id,
                        partition_keys=partition_keys,
                        partition_types=partition_types_for(partition_keys),
                        contract_id=contract.dataset_id if typed else None,
                        contract_version=contract.version if typed else None,
                        schema_version=SCHEMA_VERSION if typed else None,
                    ),
                    revisao,
                    force=force,
                )

            slot = (dataset_id, group, tuple(partition_values.items()))
            if slot not in groups:
                groups[slot] = _Group(
                    dataset_id, group, partition_values, writers[writer_key]
                )
            groups[slot].files.append((path, member))

        # Os grupos de um escritor dividem uma conexão DuckDB
        # (``LakeWriter.session()``), em vez de abrir uma por período; ela fecha ao
        # fim dos grupos dele, antes de o próximo escritor começar. Um dataset só tem
        # mais de um escritor quando tem período em ``REVISAO_POR_PERIODO``, e então
        # as sessões vêm uma de cada vez: com duas abertas o buffer pool do DuckDB
        # dobra no processo (o ``sih-sp`` de 2009/09 tem 8 milhões de linhas).
        by_writer: dict[LakeWriter, list[_Group]] = {}
        for item in groups.values():
            by_writer.setdefault(item.writer, []).append(item)
        for items in by_writer.values():
            with items[0].writer.session():
                for item in items:
                    self._write_group(item, result)

        # As bases auxiliares são poucas e pequenas: uma sessão por writer, fechada
        # ao fim delas.
        with ExitStack() as sessions:

            def writer_for(dataset_id: str, keys: list[str]) -> LakeWriter:
                key = f"{dataset_id}:{','.join(keys)}"
                if key not in bases:
                    bases[key] = _novo_writer(
                        lake_dir / SOURCE_ID / dataset_id,
                        lake_bases.descriptor(dataset_id, keys),
                        REVISAO_DO_CONVERSOR.get(dataset_id),
                        force=force,
                    )
                    sessions.enter_context(bases[key].session())
                return bases[key]

            lake_bases.convert_base_zips(
                base_zips,
                writer_for,
                result,
                territorial_only=lake_bases.territorial_request(allowed),
            )
            self._convert_dominios(
                dominio_zips, writer_for, result, allowed, input_dir.is_dir()
            )
        return result

    @staticmethod
    def _convert_dominios(
        dominio_zips: list[Path],
        writer_for: Callable[[str, list[str]], LakeWriter],
        result: ConvertResult,
        allowed: set[str] | None,
        varredura: bool,
    ) -> None:
        """Converte as tabelas auxiliares (``dominio-*``) e gera ``dominio-colunas``.

        Só vale a versão mais nova de cada ZIP (``select_current``). O
        ``dominio-colunas`` vem dos contratos, não do bruto: sai quando a pasta
        traz ZIPs de domínio (ou quando pedido), e só é regravado se mudou.
        """
        converter = f"datasus-fetcher {__version__}"
        vigentes = list(select_current(dominio_zips))
        result.skipped += len(dominio_zips) - len(vigentes)
        lake_dominios.convert_dominio_zips(
            vigentes, writer_for, result, converter, contrato, allowed
        )
        pedido = allowed is not None and bool(
            allowed.intersection(lake_dominios.GERADOS)
        )
        gerar = any(
            lake_dominios.wants_dominio(d, allowed) for d in lake_dominios.GERADOS
        )
        if varredura and (dominio_zips or pedido) and gerar:
            lake_dominios.convert_colunas(
                writer_for, result, converter, contrato, meta.datasets
            )

    @staticmethod
    def _write_group(item: _Group, result: ConvertResult) -> None:
        """Write the grouped Parquet of a period without holding it in memory.

        Each raw file that has to be written is decoded on its own, written to a
        temporary Parquet and released before the next one is read; a file that
        cannot be decoded is reported and left out *before* the writer starts, so
        no decode is repeated. ``LakeWriter.write_group`` then merges the
        temporary files in DuckDB, spilling to disk, and writes the period's file
        once, sorted by the member columns and ``_origem``, as ``write_member``
        left it; each temporary file is removed as soon as the writer has copied
        it. The peak follows the largest raw file, never the period (``sia-pa``:
        52 million rows by 62 columns in a month).

        The rows a file had in the Parquet stay if it is left out
        (``prune=False``), as do members whose raw file is gone; only a preliminary
        member whose final version is in the period leaves it. A period the
        writer refuses because the members' columns or types differ is written
        again, still in one pass and still from temporary Parquet files, with
        ``schema`` declaring for each column the type DuckDB gives it when the
        members (and the rows the file already has) are united by column name,
        which is what writing them one by one did; it is counted in
        ``result.fallbacks``. No member is ever held whole in memory: the old
        member-by-member write (``LakeWriter.write_member``) collects the
        member's frame (the SINAN-DENG of 2024, 6.6 million rows by 122 columns,
        took more than 16 GB). Any other refusal (rows that do not add up, a file
        that is not the group) is an error of the period.
        """
        converter_tag = f"datasus-fetcher {__version__}"
        contract = contrato(item.dataset_id)
        remaining = list(item.files)
        conform_keys = tuple(
            dict.fromkeys([*item.partitions, *(k for _, m in remaining for k in m)])
        )
        scratch = os.environ.get(LAKE_SCRATCH_ENV)
        if scratch:
            Path(scratch).mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(
            prefix="datasus-members-", dir=scratch or None
        ) as tmp:
            stage = Path(tmp)
            staged: dict[Path, Path] = {}
            member_meta: dict[
                Path, tuple[dict[str, int], dict[str, Any], list[str]]
            ] = {}

            counter = itertools.count()
            asked: list[Path] = []

            def decode(path: Path) -> Path:
                """The member's rows as a temporary Parquet (decoded once)."""
                if path in staged:
                    return staged[path]
                out = stage / f"{next(counter):06d}.parquet"
                try:
                    _write_member(path, item.dataset_id, out)
                    if contract is not None:
                        member_meta[path] = conform_staged_parquet(
                            out,
                            contrato_do_arquivo(item.dataset_id, path),
                            partition_keys=conform_keys,
                        )
                except Exception as exc:
                    out.unlink(missing_ok=True)
                    raise _MemberFailed(path, exc) from exc
                staged[path] = out
                return out

            def release(path: Path) -> Path:
                # The writer copied the member it asked for last before asking
                # for this one: its temporary file is no longer needed.
                for done in asked:
                    staged.pop(done).unlink(missing_ok=True)
                asked.clear()
                out = decode(path)
                asked.append(path)
                return out

            # Decode up front what the writer would ask for, so a bad file is
            # dropped now and the writer runs once. The members that have to be
            # decoded are found first (cheap) and then decoded together, several
            # at a time when ``DATASUS_DECODE_WORKERS`` allows; the errors come out
            # in the group's order either way.
            dropped: dict[Path, str] = {}
            to_decode: list[Path] = []
            for path, _member in remaining:
                try:
                    if not item.writer.is_current_member(
                        path,
                        group_key=item.group,
                        partitions=item.partitions,
                        contract=contract,
                    ):
                        to_decode.append(path)
                except Exception as exc:
                    dropped[path] = _error_detail(exc)
            dropped.update(
                LakeConverter._decode_members(
                    item,
                    to_decode,
                    stage,
                    staged,
                    decode,
                    member_meta=member_meta,
                    apply_contract=contract is not None,
                    partition_keys=conform_keys,
                )
            )
            if dropped:
                for path, _member in list(remaining):
                    if path in dropped:
                        result.errors.append(f"{path.name}: {dropped[path]}")
                remaining = [(p, m) for p, m in remaining if p not in dropped]

            declared: dict[str, str] | None = None
            differing: dict[str, list[str]] = {}
            if contract is not None and staged and remaining:
                writing = [p for p, _m in remaining if p in to_decode]
                if LakeConverter._typed_columns_differ(
                    item,
                    [staged[p] for p, _m in remaining if p in staged],
                    keep_existing=LakeConverter._file_carries_rows(item, writing),
                ):
                    try:
                        declared, differing = LakeConverter._united_schema(
                            item,
                            [staged[p] for p, _m in remaining if p in staged],
                            keep_existing=LakeConverter._file_carries_rows(
                                item, writing
                            ),
                        )
                    except Exception as union_exc:
                        result.errors.append(
                            f"{item.group}: {_error_detail(union_exc)}"
                        )
                        return
            while remaining:
                # With a declared schema every temporary file is kept until the
                # period ends (the union was computed from all of them).
                take = decode if declared is not None else release
                members = [
                    GroupMember(
                        path,
                        data=lambda path=path, take=take: take(path),
                        columns=m,
                        contract=contract,
                        cast_nulls=member_meta.get(path, ({}, {}, []))[0],
                        cast_report=member_meta.get(path, ({}, {}, []))[1],
                        missing_columns=member_meta.get(path, ({}, {}, []))[2],
                    )
                    for path, m in remaining
                ]
                try:
                    written = item.writer.write_group(
                        item.group,
                        members,
                        partitions=item.partitions,
                        converter=converter_tag,
                        prune=LakeConverter._so_sobram_preliminares(
                            item, [p for p, _m in remaining]
                        ),
                        sort_by=[*remaining[0][1], ORIGIN_COLUMN],
                        schema=declared,
                    )
                except _MemberFailed as failed:
                    # Only a file the up-front pass saw as current but the writer
                    # did not (its member columns changed) can fail here.
                    result.errors.append(
                        f"{failed.path.name}: {_error_detail(failed.cause)}"
                    )
                    remaining = [(p, m) for p, m in remaining if p != failed.path]
                    continue
                except LakeError as exc:
                    if declared is not None:
                        # Second refusal, with the union declared: the union itself
                        # loses information, or the error is another one (rows that
                        # do not add up, a file that is not the group).
                        lossy = _LOSSY_HINT in str(exc) or _SCHEMA_HINT in str(exc)
                        message = (
                            _lossy_union_message(exc, differing)
                            if lossy
                            else _error_detail(exc)
                        )
                        result.errors.append(f"{item.group}: {message}")
                        return
                    if _SCHEMA_HINT not in str(exc):
                        result.errors.append(f"{item.group}: {_error_detail(exc)}")
                        return
                    logger.warning(
                        "lake: group %s refused (%s); declaring the union of the "
                        "members' types",
                        item.group,
                        _first_line(exc),
                    )
                    result.fallbacks += 1
                    # The writer released the temporary files as it went: decode
                    # again the members it has to write, all of them kept this time.
                    for done in asked:
                        released = staged.pop(done, None)
                        if released is not None:
                            released.unlink(missing_ok=True)
                    asked.clear()
                    # Not the ones that already failed and left the period.
                    kept = {p for p, _m in remaining}
                    again = LakeConverter._decode_members(
                        item,
                        [p for p in to_decode if p in kept],
                        stage,
                        staged,
                        decode,
                        member_meta=member_meta,
                        apply_contract=contract is not None,
                        partition_keys=conform_keys,
                    )
                    if again:
                        for path, _member in list(remaining):
                            if path in again:
                                result.errors.append(f"{path.name}: {again[path]}")
                        remaining = [(p, m) for p, m in remaining if p not in again]
                    writing = [p for p, _m in remaining if p in to_decode]
                    try:
                        declared, differing = LakeConverter._united_schema(
                            item,
                            [staged[p] for p, _m in remaining if p in staged],
                            keep_existing=LakeConverter._file_carries_rows(
                                item, writing
                            ),
                        )
                    except Exception as union_exc:
                        result.errors.append(
                            f"{item.group}: {_error_detail(union_exc)}"
                        )
                        return
                    continue
                except (OSError, pl.exceptions.PolarsError, Exception) as exc:
                    result.errors.append(f"{item.group}: {_error_detail(exc)}")
                    return
                done = len(written.written)
                result.converted += done
                result.skipped += len(members) - done
                return

    @staticmethod
    def _decode_members(
        item: _Group,
        paths: list[Path],
        stage: Path,
        staged: dict[Path, Path],
        decode: Callable[[Path], Path],
        *,
        member_meta: dict[Path, tuple[dict[str, int], dict[str, Any], list[str]]]
        | None = None,
        apply_contract: bool = False,
        partition_keys: tuple[str, ...] | None = None,
    ) -> dict[Path, str]:
        """Decode ``paths`` into ``stage`` (through ``decode``); the failures by file.

        With ``DATASUS_DECODE_WORKERS`` above 1 and enough work in the period the
        members are decoded in worker processes, a limited number at a time and
        within a memory ceiling (see ``datasus_fetcher._decode_pool``); each one
        gives the same temporary Parquet as ``decode`` would. A member the workers
        could not decode (a worker that died) is decoded here, one at a time.
        """
        workers = _decode_pool.configured_workers()
        retry = list(paths)
        failed: dict[Path, str] = {}
        if workers > 1 and len(paths) > 1:
            jobs = [
                _decode_pool.Job(
                    path,
                    stage / f"pool-{index:06d}.parquet",
                    _dbf_bytes(path),
                    _piece_cells(path),
                    _decode_pool.estimate_member_cells(path),
                )
                for index, path in enumerate(paths)
            ]
            if _decode_pool.should_parallelize(jobs, workers):
                outcomes = _decode_pool.run_jobs(
                    jobs,
                    item.dataset_id,
                    workers=min(workers, len(jobs)),
                    budget=_decode_pool.configured_budget(),
                    apply_contract=apply_contract,
                    partition_keys=(
                        tuple(item.partitions)
                        if partition_keys is None
                        else partition_keys
                    ),
                )
                retry = []
                for job in jobs:
                    outcome = outcomes[job.path]
                    if outcome.retry:
                        retry.append(job.path)
                    elif outcome.error is not None:
                        failed[job.path] = _error_detail(RuntimeError(outcome.error))
                    else:
                        staged[job.path] = job.out
                        if member_meta is not None:
                            member_meta[job.path] = (
                                outcome.cast_nulls,
                                outcome.cast_report,
                                outcome.missing_columns,
                            )
        for path in retry:
            try:
                decode(path)
            except _MemberFailed as exc:
                failed[path] = _error_detail(exc.cause)
        return failed

    @staticmethod
    def _typed_columns_differ(
        item: _Group, parts: list[Path], *, keep_existing: bool = True
    ) -> bool:
        """Whether staged typed members (or the existing file) differ in columns."""
        import pyarrow.parquet as pq

        reserved = {
            ORIGIN_COLUMN,
            *item.partitions,
            *(c for _path, member in item.files for c in member),
        }
        col_sets: set[frozenset[str]] = set()
        if keep_existing:
            existing = (
                partition_dir(item.writer.dataset_dir, item.partitions)
                / f"{item.group}.parquet"
            )
            if existing.is_file():
                col_sets.add(frozenset(pq.read_schema(existing).names) - reserved)
        for part in parts:
            col_sets.add(frozenset(pq.read_schema(part).names) - reserved)
        return len(col_sets) > 1

    @staticmethod
    def _file_carries_rows(item: _Group, writing: list[Path]) -> bool:
        """Whether the period's existing file keeps rows after this write.

        It does when its footer lists a member that is not among the ones being
        written now: a member that is current (its rows are copied from the file)
        or one that is not in this run (``prune=False`` carries it over). When
        every member of the footer is rewritten, or the file is not a grouped file,
        none of its rows survives and neither its column names nor its types may
        shape the union (a file from an older converter has other names, a
        ``_deleted`` column and other types).
        """
        members = LakeConverter._existing_members(item)
        return bool(members - {file_key(path) for path in writing})

    @staticmethod
    def _so_sobram_preliminares(item: _Group, paths: list[Path]) -> bool:
        """Se o Parquet do período só tem a mais preliminares já com definitivo.

        É o único caso em que o membro fora desta rodada sai do Parquet: as linhas dele
        são as do definitivo (:func:`_vigentes`), que está em ``paths``. Havendo
        qualquer outro membro a mais (o bruto sumiu ou não abriu), nada sai.
        """
        chaves = {file_key(path) for path in paths}
        sobra = LakeConverter._existing_members(item) - chaves
        return bool(sobra) and all(
            k.endswith(_PRELIMINAR) and k.removesuffix(_PRELIMINAR) in chaves
            for k in sobra
        )

    @staticmethod
    def _existing_members(item: _Group) -> set[str]:
        """The members the footer of the period's file lists (none if unreadable)."""
        import pyarrow as pa
        import pyarrow.parquet as pq

        existing = (
            partition_dir(item.writer.dataset_dir, item.partitions)
            / f"{item.group}.parquet"
        )
        if not existing.is_file():
            return set()
        try:
            footer = pq.read_schema(existing).metadata or {}
            members = json.loads(footer[b"quantilica.members"])
        except (OSError, KeyError, ValueError, pa.ArrowException):
            return set()
        return set(members) if isinstance(members, dict) else set()

    @staticmethod
    def _united_schema(
        item: _Group, parts: list[Path], *, keep_existing: bool = True
    ) -> tuple[dict[str, str], dict[str, list[str]]]:
        """The type of each data column once ``parts`` (and the file) are united.

        DuckDB's own rule for ``UNION ALL BY NAME``, which is what the writer
        applied member after member (the file first, then each member in turn):
        an integer next to text becomes text, ``DECIMAL(8,2)`` next to
        ``DECIMAL(10,1)`` the ``DECIMAL`` that holds both, a column of ``NULL`` takes
        the others' type. Only the Parquet footers are read. The partition keys,
        the member columns and ``_origem`` belong to the writer and stay out. The
        existing file counts only with ``keep_existing`` (rows of it survive this
        write, see :meth:`_file_carries_rows`).

        Returns the united types and, for the columns the sources type differently, the
        distinct types they bring (to explain a union that loses information).
        """
        import duckdb

        sources: list[Path] = []
        existing = (
            partition_dir(item.writer.dataset_dir, item.partitions)
            / f"{item.group}.parquet"
        )
        if keep_existing and existing.is_file():
            sources.append(existing)
        sources.extend(parts)
        if not sources:
            return {}, {}
        reserved = {
            ORIGIN_COLUMN,
            *item.partitions,
            *(c for _path, member in item.files for c in member),
        }

        def literal(path: Path) -> str:
            return "'" + str(path).replace("'", "''") + "'"

        query = " UNION ALL BY NAME ".join(
            f"SELECT * FROM read_parquet({literal(path)}, hive_partitioning=false)"
            for path in sources
        )
        conn = duckdb.connect()
        try:
            described = conn.execute(f"DESCRIBE {query}").fetchall()
            brought: dict[str, list[str]] = {}
            for path in sources:
                own = conn.execute(
                    f"DESCRIBE SELECT * FROM read_parquet({literal(path)}, "
                    "hive_partitioning=false)"
                ).fetchall()
                for row in own:
                    kinds = brought.setdefault(row[0], [])
                    if row[1] not in kinds:
                        kinds.append(row[1])
        finally:
            conn.close()
        united = {row[0]: row[1] for row in described if row[0] not in reserved}
        differing = {
            c: kinds
            for c, kinds in brought.items()
            if c in united and len(set(kinds) - {"NULL"}) > 1
        }
        return united, differing

    def inventory(self, input_dir: Path) -> list[Planned]:
        """Um ``Planned`` por arquivo bruto: o dataset ou o motivo de ignorar.

        Reaproveita o roteamento de :meth:`convert` (``route_file`` e a escolha
        do ZIP territorial mais recente) numa única varredura de ``input_dir``,
        sem abrir nenhum arquivo:

        - ``.dbc``/``.dbf``: o dataset de ``route_file`` (sem dataset
          identificável, o item fica sem destino nem motivo, como o erro de
          ``convert``); as versões anteriores de um mesmo bruto
          (``X@20260906.dbc`` ao lado de ``X@20261016.dbc``) e o preliminar que já
          tem definitivo vêm como ``"superado"``;
        - ``.zip`` de base auxiliar (população do IBGE, base territorial,
          conversão do TabWin): o dataset da pasta; as versões anteriores do mesmo
          ZIP (população e conversão) e os ZIPs de ``base-territorial`` anteriores
          ao mais recente vêm como ``"superado"``;
        - qualquer outro arquivo (mapas, ZIPs de mapas, ``.cnv``, ``.def``,
          documentação): ``"nao_tabular"``.

        Sidecars ``*.manifest.json`` e restos ``*.tmp`` não entram.

        Args:
            input_dir: Raiz dos arquivos brutos (a mesma de ``convert``).

        Returns:
            list[Planned]: Um item por arquivo, em ordem de caminho.
        """
        # Import local: o core publicado antes do contrato não tem ``Planned``.
        from quantilica.core.lake import Planned

        input_dir = Path(input_dir)
        if input_dir.is_file():
            files = [input_dir]
        elif input_dir.is_dir():
            files = sorted(
                p for p in input_dir.rglob("*") if p.is_file() and not _is_sidecar(p)
            )
        else:
            return []

        planned: list[Planned | None] = []
        dominio_zips: list[Path] = []
        zip_dominio: dict[Path, str] = {}
        dominio_slots: dict[Path, int] = {}
        base_zips: list[tuple[Path, str, None]] = []
        zip_slots: dict[Path, int] = {}
        tabular = [p for p in files if p.suffix.lower() in {".dbc", ".dbf"}]
        vigentes = _vigentes(tabular) if not input_dir.is_file() else None
        for path in files:
            suffix = path.suffix.lower()
            if suffix in {".dbc", ".dbf"}:
                if vigentes is not None and path not in vigentes:
                    planned.append(Planned(path, skip_reason="superado"))
                    continue
                dataset_id, _ = route_file(path)
                planned.append(Planned(path, dataset=dataset_id))
            elif suffix == ".zip" and (pacote := lake_dominios.pacote_de(path)):
                dominio_zips.append(path)
                zip_dominio[path] = f"{lake_dominios.PREFIXO}{pacote.sistema}"
                planned.append(None)
                dominio_slots[path] = len(planned) - 1
            elif suffix == ".zip" and not input_dir.is_file():
                dataset_id, _ = route_file(path)
                if dataset_id and lake_bases.is_base_zip(dataset_id):
                    base_zips.append((path, dataset_id, None))
                    zip_slots[path] = len(planned)
                    planned.append(None)
                else:
                    planned.append(Planned(path, skip_reason="nao_tabular"))
            else:
                planned.append(Planned(path, skip_reason="nao_tabular"))

        dominio_vigentes = set(select_current(dominio_zips))
        for path, slot in dominio_slots.items():
            planned[slot] = (
                Planned(path, dataset=zip_dominio[path])
                if path in dominio_vigentes
                else Planned(path, skip_reason="superado")
            )
        vigentes_bases = lake_bases.current_zips(base_zips)
        for path, dataset_id, _ in base_zips:
            superseded = path not in vigentes_bases
            planned[zip_slots[path]] = (
                Planned(path, skip_reason="superado")
                if superseded
                else Planned(path, dataset=dataset_id)
            )
        return [item for item in planned if item is not None]


converter = LakeConverter()
