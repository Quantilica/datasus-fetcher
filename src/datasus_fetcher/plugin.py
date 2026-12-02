# Copyright (c) 2026 Komesu, D.K.
# Licensed under the MIT License.

"""Typer plugin for quantilica-cli integration."""

from __future__ import annotations

import datetime as dt
import functools
import shutil
from pathlib import Path
from typing import Annotated, Any

import typer
from quantilica.cli.sdk import CheckPlan, CheckPlanItem, FetcherApp
from quantilica.cli.ui import get_console, setup_rich_logging
from quantilica.core.ftp import FtpClient
from quantilica.core.registry import FetcherInfo
from quantilica.core.sync import FreshnessPolicy
from rich.rule import Rule
from rich.table import Table

from datasus_fetcher import fetcher, logger, meta, snapshot
from datasus_fetcher.fetcher import FTP_HOST, MonitoredFTP
from datasus_fetcher.slicer import Slicer
from datasus_fetcher.storage import (
    DataPartition,
    RemoteFile,
    get_files_metadata,
    sidecar_proves_download,
)
from datasus_fetcher.targets import (
    _systems_to_datasets as _base_systems_to_datasets,
)
from datasus_fetcher.targets import (
    resolve_dataset_targets,
)

_DEFAULT_OUTPUT = Path("/data/datasus")
console = get_console()

_FTP_CONN: MonitoredFTP | None = None


def _systems_to_datasets(systems: list[str] | None) -> list[str] | None:
    """Expands ``--system`` values (case-insensitive, comma-separated) to datasets.

    Args:
        systems (list[str] | None): Raw ``--system`` option values.

    Returns:
        list[str] | None: Unique dataset IDs, or None when nothing requested.

    Raises:
        typer.BadParameter: On an unrecognized system/dataset name.
    """
    try:
        return _base_systems_to_datasets(systems)
    except ValueError as exc:
        raise typer.BadParameter(str(exc)) from exc


def _require_known_datasets(targets: list[str]) -> None:
    """Fail before touching the network when a dataset ID is not in the catalog.

    Args:
        targets (list[str]): Dataset IDs selected via arguments and ``--system``.

    Raises:
        typer.BadParameter: If any ID is unknown (usage error, exit code 2).
    """
    unknown = sorted(t for t in targets if t not in meta.datasets)
    if unknown:
        raise typer.BadParameter(
            f"dataset(s) não reconhecido(s): {', '.join(unknown)}. "
            "Os IDs válidos aparecem em 'quantilica datasus list' "
            "(ex.: sim-do-cid10, sinasc-dn, sih-rd); "
            "para um sistema inteiro use --system (ex.: --system sim)."
        )


def _get_ftp():
    global _FTP_CONN
    if _FTP_CONN is None:
        _FTP_CONN = fetcher.connect()
    return _FTP_CONN


# Verdadeiro só dentro do ``check`` (ver ``_tolerar_falha_de_listagem``): lá a
# falha de listagem de um dataset vira um item de plano em vez de derrubar o
# comando, para o plano dos demais datasets ser gravado.
_TOLERANT_LISTING = False

LISTING_ERROR_TYPE = "listing-error"
LISTING_ERROR_REASON = "listing-error"


# Falhas de descoberta que o ``check`` registra por dataset em vez de abortar:
# diretório recusado (550), outra recusa do FTP, conexão que não abre e erros
# transitórios (EOF, timeout...) já esgotados após as tentativas.
_LISTING_FAILURES: tuple[type[BaseException], ...] = (
    fetcher.FetchError,
    *fetcher.FTP_TRANSIENT_ERRORS,
)

# Falha de conexão geral vista durante o ``check``: os datasets seguintes a
# reaproveitam, sem repetir as tentativas de conexão para cada um.
_CONEXAO_FALHOU: BaseException | None = None


def _get_ftp_para_listar():
    """``_get_ftp`` que, no ``check``, não repete uma conexão que já falhou."""
    global _CONEXAO_FALHOU
    if _TOLERANT_LISTING and _CONEXAO_FALHOU is not None:
        raise _CONEXAO_FALHOU
    try:
        return _get_ftp()
    except _LISTING_FAILURES as exc:
        if _TOLERANT_LISTING:
            _CONEXAO_FALHOU = exc
        raise


def _listing_error_entry(group: str, kind: str, exc: BaseException) -> dict:
    """Entrada sentinela de uma listagem que falhou (vai para o plano de check)."""
    return {
        "id": f"{LISTING_ERROR_TYPE}:{group}:{kind}",
        "url": getattr(exc, "directory", "") or "",
        "group": group,
        "dataset": group,
        "type": LISTING_ERROR_TYPE,
        "kind": kind,
        "error": str(exc) or type(exc).__name__,
        "error_class": type(exc).__name__,
        "size": None,
    }


def datasus_list_datasets(
    group: str, *, docs: bool = True, aux: bool = True
) -> list[dict]:
    """Lists dataset entries for a specific group (dataset ID).

    Metadata-first: when ``DATASUS_METADATA_DIR`` points to a fresh
    ``datasus-metadata`` snapshot, it is used instead of the FTP ``LIST``
    (see :mod:`datasus_fetcher.snapshot`); otherwise falls back to the FTP.

    Args:
        group (str): The dataset ID (e.g., 'sih-rd').
        docs (bool): Whether documentation files were asked for. When not, a
            failure to list them is a WARNING and the data still comes back.
        aux (bool): Same, for the auxiliary tables.

    Returns:
        list[dict]: A list of dataset entries.

    Raises:
        fetcher.ListingError: A needed FTP directory could not be listed (550).
            Inside ``check`` (see ``_TOLERANT_LISTING``) it becomes a
            ``listing-error`` entry instead.
    """
    entries = []

    if group in meta.datasets:
        try:
            files = snapshot.snapshot_data_files(group)
            if files is None:
                files = fetcher.list_dataset_files(_get_ftp_para_listar(), group)
        except _LISTING_FAILURES as exc:
            if not _TOLERANT_LISTING:
                raise
            logger.error(
                "dataset %s: listagem falhou (%s: %s)", group, type(exc).__name__, exc
            )
            entries.append(_listing_error_entry(group, "data", exc))
            files = []
        for f in files:
            entries.append(
                {
                    "id": f.filename,
                    "url": f.full_path,
                    "group": group,
                    "dataset": group,
                    "partition": str(f.partition) if f.partition else "—",
                    "remote_file": f,
                    "type": "data",
                    "size": f.size,
                }
            )

    for kind, registry, list_fn, wanted in (
        ("doc", meta.docs, fetcher.list_documentation_files, docs),
        ("aux", meta.auxiliary_tables, fetcher.list_auxiliary_tables_files, aux),
    ):
        if group not in registry:
            continue
        try:
            support = snapshot.snapshot_support_files(kind, group)
            if support is None:
                support = list_fn(_get_ftp_para_listar(), group)
        except _LISTING_FAILURES as exc:
            if not wanted and isinstance(exc, fetcher.ListingError):
                logger.warning(
                    "%s files of %s not listed (not requested; data unaffected): %s",
                    kind,
                    group,
                    exc,
                )
            elif _TOLERANT_LISTING:
                logger.error(
                    "dataset %s: listagem de %s falhou (%s: %s)",
                    group,
                    kind,
                    type(exc).__name__,
                    exc,
                )
                entries.append(_listing_error_entry(group, kind, exc))
            else:
                raise
            continue
        for item in support:
            entries.append(
                {
                    "id": item["filename"],
                    "url": item["full_path"],
                    "group": group,
                    "dataset": group,
                    "type": kind,
                    "datetime": item["datetime"],
                    "size": item["size"],
                    "extension": item.get("extension"),
                }
            )

    return entries


def datasus_path_builder(output_dir: Path, entry: dict, last_modified) -> Path:
    """Builds the local file path for a dataset entry.

    Args:
        output_dir (Path): The base output directory.
        entry (dict): The dataset entry metadata.
        last_modified: The last modified timestamp.

    Returns:
        Path: The constructed local file path.
    """
    if entry["type"] == "data":
        from datasus_fetcher.storage import get_data_filepath

        return get_data_filepath(output_dir, entry["remote_file"])
    elif entry["type"] == "doc":
        filename, extension = entry["id"].rsplit(".", 1)
        filename = f"{filename}@{entry['datetime']:%Y%m%d}.{extension}"
        return output_dir / "_documentacao" / entry["dataset"] / filename
    elif entry["type"] == "aux":
        filename, extension = entry["id"].rsplit(".", 1)
        filename = f"{filename}@{entry['datetime']:%Y%m%d}.{extension}"
        return output_dir / "_auxiliar" / entry["dataset"] / filename
    return output_dir / (entry.get("id") or "unknown")


def _entry_to_plan_dict(entry: dict) -> dict:
    """Return a JSON-serializable copy of a dataset entry.

    DATASUS entries carry rich objects (``RemoteFile``/``DataPartition`` and
    ``datetime`` stamps) that ``CheckPlan.to_json`` cannot serialize. They are
    converted to tagged dicts that :func:`_entry_from_plan_dict` restores.

    Args:
        entry (dict): The dataset entry produced by ``datasus_list_datasets``.

    Returns:
        dict: A JSON-serializable copy of the entry.
    """
    return _to_jsonable(entry)


def _to_jsonable(obj: Any) -> Any:
    """Recursively convert rich DATASUS values to JSON-safe structures."""
    if isinstance(obj, RemoteFile):
        return {
            "__remote_file__": True,
            "filename": obj.filename,
            "full_path": obj.full_path,
            "datetime": _to_jsonable(obj.datetime),
            "extension": obj.extension,
            "size": obj.size,
            "dataset": obj.dataset,
            "preliminary": obj.preliminary,
            "partition": _to_jsonable(obj.partition),
        }
    if isinstance(obj, DataPartition):
        return {
            "__data_partition__": True,
            "uf": obj.uf,
            "year": obj.year,
            "month": obj.month,
            "version": obj.version,
        }
    if isinstance(obj, dt.datetime):
        return {"__datetime__": True, "value": obj.isoformat()}
    if isinstance(obj, dt.date):
        return {"__date__": True, "value": obj.isoformat()}
    if isinstance(obj, dict):
        return {key: _to_jsonable(value) for key, value in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_to_jsonable(value) for value in obj]
    return obj


def _entry_from_plan_dict(data: dict) -> dict:
    """Restore a dataset entry deserialized from a check plan.

    Inverse of :func:`_entry_to_plan_dict`: tagged dicts become
    ``RemoteFile``/``DataPartition``/``datetime`` objects again so the entry
    works with the slicer, the path builder and the download path.

    Args:
        data (dict): The entry payload stored in the plan (``item.entry``).

    Returns:
        dict: The rehydrated dataset entry.
    """
    return _from_jsonable(data)


def _from_jsonable(obj: Any) -> Any:
    """Recursively restore values serialized by :func:`_to_jsonable`."""
    if isinstance(obj, dict):
        if obj.get("__remote_file__"):
            partition = _from_jsonable(obj.get("partition"))
            return RemoteFile(
                filename=obj.get("filename", ""),
                full_path=obj.get("full_path", ""),
                datetime=_from_jsonable(obj.get("datetime")),
                extension=obj.get("extension", ""),
                size=obj.get("size") or 0,
                dataset=obj.get("dataset", ""),
                preliminary=bool(obj.get("preliminary", False)),
                partition=partition
                if isinstance(partition, DataPartition)
                else DataPartition(),
            )
        if obj.get("__data_partition__"):
            return DataPartition(
                uf=obj.get("uf"),
                year=obj.get("year"),
                month=obj.get("month"),
                version=obj.get("version"),
            )
        if obj.get("__datetime__"):
            return dt.datetime.fromisoformat(obj["value"])
        if obj.get("__date__"):
            return dt.date.fromisoformat(obj["value"])
        return {key: _from_jsonable(value) for key, value in obj.items()}
    if isinstance(obj, list):
        return [_from_jsonable(value) for value in obj]
    return obj


def _entry_last_modified(entry: dict):
    """Extract the remote last-modified datetime of an entry, when available.

    Args:
        entry (dict): The dataset entry produced by ``datasus_list_datasets``.

    Returns:
        datetime.datetime | None: The listing timestamp (a ``date`` becomes
        midnight), or None when absent.
    """
    if entry.get("type") == "data":
        remote_file = entry.get("remote_file")
        if isinstance(remote_file, RemoteFile):
            raw = remote_file.datetime
        elif isinstance(remote_file, dict):
            if remote_file.get("__datetime__"):
                raw = remote_file
            else:
                raw = remote_file.get("datetime")
        else:
            raw = None
    else:
        raw = entry.get("datetime")
    if isinstance(raw, dt.datetime):
        return raw
    if isinstance(raw, dt.date):
        return dt.datetime.combine(raw, dt.time())
    if isinstance(raw, dict) and (raw.get("__datetime__") or raw.get("__date__")):
        try:
            parsed = dt.datetime.fromisoformat(str(raw["value"]))
        except ValueError:
            return None
        return parsed
    return None


def _entry_proved_by_sidecar(entry: dict, output_dir: Path) -> bool:
    """True when the data file is absent but its sidecar manifest proves it.

    The collection ships the downloaded files to a remote store and keeps only
    ``<file>.manifest.json``. Such an entry is "already downloaded" when the
    sidecar at the destination path (whose ``@YYYYMMDD`` is the listing date)
    has the listing's size and remote path, and a remote date that is not
    newer (:func:`datasus_fetcher.storage.sidecar_proves_download`). Everything
    comes from the listing already in hand: no connection. A present data file
    is left to the host (as before) and any doubt returns False.

    Args:
        entry (dict): Dataset entry from :func:`datasus_list_datasets`.
        output_dir (Path): Destination directory used for path computation.

    Returns:
        bool: True when the entry can be skipped without a download.
    """
    if entry.get("type") not in ("data", "doc", "aux"):
        return False
    try:
        local = datasus_path_builder(output_dir, entry, None)
        if local.exists():
            return False
        size = entry.get("size")
        return sidecar_proves_download(
            local,
            size if isinstance(size, int) else 0,
            remote_datetime=_entry_last_modified(entry),
            remote_path=str(entry.get("url") or "") or None,
        )
    except (KeyError, TypeError, ValueError, AttributeError, OSError):
        return False


# Prefixo do ``reason`` dos itens que o reclassificador do banco decidiu.
_DB_REASON_PREFIX = "pg-"


def _drop_entries_proved_by_sidecar(
    entries: list[dict],
    output_dir: Path,
    keep: frozenset[int] = frozenset(),
) -> tuple[list[dict], int]:
    """Splits off the entries already proved by their sidecar manifest.

    Args:
        entries (list[dict]): Entries selected for download.
        output_dir (Path): Destination directory.
        keep (frozenset[int]): ``id()`` of entries that must stay in the queue
            whatever the manifest says (a decision of the database
            reclassifier in a plan).

    Returns:
        tuple[list[dict], int]: The entries still to download and how many
        were dropped.
    """
    pending = [
        e
        for e in entries
        if id(e) in keep or not _entry_proved_by_sidecar(e, output_dir)
    ]
    return pending, len(entries) - len(pending)


def _datasus_check_entry(entry: dict, output_dir: Path) -> CheckPlanItem:
    """Build a freshness verdict for one DATASUS entry without downloading.

    The generic SDK probe uses HTTP ``HEAD``, which ``FtpClient`` does not
    implement, so freshness here is the honest local heuristic: an entry
    whose stamped local file already exists is ``skip-up-to-date``, otherwise
    ``download``. An entry whose data file is absent but whose sidecar manifest
    proves the download (same size and remote path as the listing; see
    :func:`_entry_proved_by_sidecar`) is also ``skip-up-to-date``, with reason
    ``manifest-fresh`` (the host's own reason for this case). The remote date
    is the ``@YYYYMMDD`` of the stamped path: a changed date is a new path
    with no sidecar, hence ``download``. ``remote_last_modified`` carries the
    FTP listing timestamp in ISO 8601 (None when the listing omits it);
    ``remote_size`` carries the remote size. The stored entry is serialized via
    :func:`_entry_to_plan_dict` so ``check --json`` round-trips through
    ``sync --from-plan``.

    Args:
        entry (dict): Dataset entry from :func:`datasus_list_datasets`.
        output_dir (Path): Destination directory used for path computation.

    Returns:
        CheckPlanItem: The freshness verdict for the entry.
    """
    dataset = str(
        entry.get("group") or entry.get("dataset") or entry.get("id") or "datasets"
    )
    eid = str(entry.get("id", "unknown"))
    if entry.get("type") == LISTING_ERROR_TYPE:
        # Sobrevive à reclassificação do plano (``skip-unavailable`` é mantido) e é
        # lido por ``sync --from-plan``, que o conta nos erros.
        return CheckPlanItem(
            dataset=dataset,
            id=eid,
            url=str(entry.get("url", "")),
            partition=None,
            local_path="",
            remote_etag=None,
            remote_last_modified=None,
            remote_size=None,
            local_exists=False,
            action="skip-unavailable",
            reason=LISTING_ERROR_REASON,
            entry=dict(entry),
        )
    partition = entry.get("partition")
    local = datasus_path_builder(output_dir, entry, None)
    exists = local.exists()
    by_sidecar = not exists and _entry_proved_by_sidecar(entry, output_dir)
    size = entry.get("size")
    last_modified = _entry_last_modified(entry)
    if exists:
        action, reason = "skip-up-to-date", "local-exists"
    elif by_sidecar:
        action, reason = "skip-up-to-date", "manifest-fresh"
    else:
        action, reason = "download", "not-present"
    return CheckPlanItem(
        dataset=dataset,
        id=eid,
        url=str(entry.get("url", "")),
        partition=partition if isinstance(partition, str) else None,
        local_path=str(local),
        remote_etag=None,
        remote_last_modified=(
            last_modified.isoformat() if last_modified is not None else None
        ),
        remote_size=size if isinstance(size, int) else None,
        local_exists=exists or by_sidecar,
        action=action,
        reason=reason,
        entry=_entry_to_plan_dict(entry),
    )


fetcher_app = FetcherApp(
    name="datasus-fetcher",
    help="Dados brutos do DATASUS (SIH, SIM, CNES, etc.).",
    info=FetcherInfo(
        id="datasus",
        nome="DATASUS - Microdados do SUS",
        orgao="Departamento de Informática do Sistema Único de Saúde "
        "(DATASUS), Ministério da Saúde",
        licenca=(
            "Sem licença declarada; dados públicos pela Lei 12.527/2011 (LAI) "
            "e Decreto 8.777/2016"
        ),
        homepage="https://datasus.saude.gov.br",
        cadencia="monthly",
        dominio="saude",
    ),
    groups_dict=meta.datasets,
    aliases_dict={},
    list_datasets=datasus_list_datasets,
    path_builder=datasus_path_builder,
    default_output=_DEFAULT_OUTPUT,
    client=FtpClient(FTP_HOST),
    freshness_policy=FreshnessPolicy.HEAD_OR_MANIFEST,
)

app = fetcher_app.app

# O probe generico do SDK usa HTTP HEAD (inexistente no FtpClient); o probe
# acima evita o veredito "metadata-unavailable" para tudo e garante entradas
# serializaveis no plano (``check --json`` -> ``sync --from-plan``).
fetcher_app.check_entry = _datasus_check_entry  # type: ignore[method-assign]


def _tolerar_falha_de_listagem(callback):
    """Roda o ``check`` do host com a falha de listagem tolerada.

    O ``check`` é a primeira etapa do plano noturno: se um dataset com 550 o
    derrubasse, não haveria plano e o fluxo cairia num ``sync`` completo. Com a
    tolerância, a falha vira um item ``skip-unavailable``/``listing-error`` (e
    uma linha ERROR no log); o plano dos demais datasets é gravado e o
    ``sync --from-plan`` conta a falha nos erros (saída 3 ou 1).
    """

    @functools.wraps(callback)
    def _wrapper(*args, **kwargs):
        global _TOLERANT_LISTING, _CONEXAO_FALHOU
        anterior, _TOLERANT_LISTING = _TOLERANT_LISTING, True
        _CONEXAO_FALHOU = None
        try:
            return callback(*args, **kwargs)
        finally:
            _TOLERANT_LISTING = anterior
            _CONEXAO_FALHOU = None

    return _wrapper


for _info in app.registered_commands:
    if _info.name == "check":
        _info.callback = _tolerar_falha_de_listagem(_info.callback)


@app.command("list")
def cmd_list(
    datasets: Annotated[
        list[str] | None,
        typer.Argument(help="Datasets a listar (omitir para todos)"),
    ] = None,
    systems: Annotated[
        list[str] | None,
        typer.Option(
            "-s",
            "--system",
            help=(
                "Sistema(is) a listar (ex: sim, sinasc). Aceita valores "
                "separados por vírgula e múltiplas ocorrências; "
                "case-insensitive"
            ),
        ),
    ] = None,
    verbose: Annotated[bool, typer.Option("--verbose", help="Logs detalhados")] = False,
) -> None:
    """Listar datasets disponíveis no DATASUS."""
    setup_rich_logging(verbose, console=console)
    systems = _systems_to_datasets(systems)
    targets = resolve_dataset_targets(datasets, systems) or list(meta.datasets.keys())
    _require_known_datasets(targets)
    with console.status("[cyan]Conectando ao FTP do DATASUS...[/cyan]"):
        _get_ftp()

    total_size = total_files = 0
    t = Table(show_header=True, header_style="bold")
    t.add_column("Dataset", style="cyan")
    t.add_column("Arquivos (Data)", justify="right")
    t.add_column("Tamanho (Data)", justify="right")

    listing_errors: list[tuple[str, str]] = []
    for dataset in sorted(targets):
        try:
            files = [
                e
                for e in datasus_list_datasets(dataset, docs=False, aux=False)
                if e["type"] == "data"
            ]
        except fetcher.ListingError as exc:
            listing_errors.append((dataset, str(exc)))
            continue
        if not files:
            continue
        size = sum(f["size"] or 0 for f in files)
        n = len(files)
        total_size += size
        total_files += n
        t.add_row(dataset, str(n), f"{size / 2**20:.1f} MB")

    if _FTP_CONN is not None:
        _FTP_CONN.close()
    console.print(t)
    console.print(
        f"[bold]Total:[/bold] {total_files} arquivos, {total_size / 2**30:.1f} GB"
    )
    if listing_errors:
        console.print(f"[red]{len(listing_errors)} dataset(s) sem listagem:[/red]")
        for eid, emsg in listing_errors:
            console.print(f"  {eid}: {emsg}")
        raise typer.Exit(1)


# Mesmo contrato do ``sync`` do ``FetcherApp`` (quantilica-cli >= 0.19.0,
# ``EXIT_SYNC_PARTIAL``): 3 = parte dos arquivos baixou e parte falhou; 1 = nada
# baixou; 0 = sem erros. Definido aqui para não exigir a versão nova do host.
EXIT_SYNC_PARTIAL = 3


def sync_exit_code(downloaded: int, errors: list[tuple[str, str]]) -> int:
    """Código de saída do ``sync`` dado o resultado de ``download_datasets``."""
    if not errors:
        return 0
    return EXIT_SYNC_PARTIAL if downloaded > 0 else 1


@app.command("sync")
def cmd_sync(
    datasets: Annotated[
        list[str] | None,
        typer.Argument(help="Datasets (ex: sih-rd, cnes-dc). Omitir para todos."),
    ] = None,
    systems: Annotated[
        list[str] | None,
        typer.Option(
            "-s",
            "--system",
            help=(
                "Sistema(is) a sincronizar (ex: sim, sih). Aceita valores "
                "separados por vírgula e múltiplas ocorrências; "
                "case-insensitive"
            ),
        ),
    ] = None,
    output: Annotated[
        Path, typer.Option("-o", "--output", help="Diretório de saída")
    ] = _DEFAULT_OUTPUT,
    start: Annotated[
        str,
        typer.Option("--start", help="Período inicial (ex: 2001 ou 2001-01)"),
    ] = "",
    end: Annotated[
        str,
        typer.Option("--end", help="Período final (ex: 2020 ou 2020-12)"),
    ] = "",
    regions: Annotated[
        list[str] | None,
        typer.Option("--regions", help="Regiões (ex: br, ac, am)"),
    ] = None,
    threads: Annotated[
        int, typer.Option("-t", "--threads", help="Downloads simultâneos")
    ] = 2,
    from_plan: Annotated[
        Path | None,
        typer.Option(
            "--from-plan",
            help="Baixar somente as entradas com ação 'download' "
            "de um plano gerado por 'check' (ignora a seleção "
            "de grupos).",
        ),
    ] = None,
    force: Annotated[
        bool,
        typer.Option(
            "--force",
            help="Ignora a checagem de frescor local (arquivo/sidecar) "
            "e baixa todas as entradas selecionadas (útil com --from-plan)",
        ),
    ] = False,
    docs: Annotated[
        bool,
        typer.Option("--docs", help="Também baixar a documentação"),
    ] = False,
    aux: Annotated[
        bool,
        typer.Option("--aux", help="Também baixar as tabelas auxiliares"),
    ] = False,
    dry_run: Annotated[
        bool, typer.Option("--dry-run", help="Listar sem baixar")
    ] = False,
    convert: Annotated[
        bool,
        typer.Option("--convert", help="Converter para Parquet após download"),
    ] = False,
    parquet_dir: Annotated[
        Path | None,
        typer.Option("--parquet-dir", help="Diretório para salvar arquivos Parquet"),
    ] = None,
    verbose: Annotated[bool, typer.Option("--verbose", help="Logs detalhados")] = False,
) -> None:
    """Sincronizar dados brutos do DATASUS."""
    setup_rich_logging(verbose, console=console)

    # Datasets cuja descoberta falhou (diretório do FTP inexistente/recusado):
    # entram nos erros do sync, nunca viram "0 arquivos".
    listing_errors: list[tuple[str, str]] = []
    decididas_pelo_banco: set[int] = set()

    if from_plan is not None:
        try:
            plan = CheckPlan.from_json(from_plan.read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            console.print(f"[red]Plano inválido: {exc}[/red]")
            raise typer.Exit(1) from None
        entries = []
        # Itens que o reclassificador do banco mandou baixar (``pg-...``): numa
        # execução manual o manifesto não passa por cima dessa decisão.
        for item in plan.items:
            if item.action != "download":
                continue
            entry = _entry_from_plan_dict(dict(item.entry))
            entries.append(entry)
            if str(item.reason or "").startswith(_DB_REASON_PREFIX):
                decididas_pelo_banco.add(id(entry))
        # Dataset cuja listagem falhou no ``check``: o plano o carrega como
        # ``skip-unavailable``/``listing-error`` e aqui vira erro do sync.
        for item in plan.items:
            if item.action == "skip-unavailable" and item.reason == (
                LISTING_ERROR_REASON
            ):
                classe = item.entry.get("error_class")
                msg = str(item.entry.get("error") or f"listagem de {item.url}")
                listing_errors.append(
                    (item.dataset, f"{classe}: {msg}" if classe else msg)
                )
        console.print(
            f"[dim]Plano {from_plan}: {len(entries)} entrada(s) "
            f"com ação 'download' de {len(plan.items)} verificada(s).[/dim]"
        )
    else:
        systems = _systems_to_datasets(systems)
        targets = resolve_dataset_targets(datasets, systems) or list(
            meta.datasets.keys()
        )
        _require_known_datasets(targets)
        slicer = Slicer(start_time=start, end_time=end, regions=regions)

        try:
            with console.status(
                "[cyan]Conectando ao FTP do DATASUS para listar arquivos...[/cyan]"
            ):
                _get_ftp()

            entries = []
            for dataset in sorted(targets):
                try:
                    dataset_entries = datasus_list_datasets(dataset, docs=docs, aux=aux)
                except fetcher.ListingError as exc:
                    # Já registrado em ERROR por fetcher._list_dir_for.
                    listing_errors.append((dataset, str(exc)))
                    continue
                for e in dataset_entries:
                    if e["type"] == "data":
                        if slicer is not None and not slicer(e["remote_file"]):
                            continue
                        entries.append(e)
                    elif e["type"] == "doc" and docs:
                        entries.append(e)
                    elif e["type"] == "aux" and aux:
                        entries.append(e)

            if _FTP_CONN is not None:
                _FTP_CONN.close()
        except KeyboardInterrupt:
            console.print("[yellow]Download cancelado pelo usuário.[/yellow]")
            raise typer.Exit(code=130) from None

    exit_code = 0
    try:
        if dry_run:
            total_size = sum(e["size"] or 0 for e in entries)
            t = Table(show_header=True, header_style="bold")
            t.add_column("Dataset", style="cyan")
            t.add_column("Tipo")
            t.add_column("Partição")
            t.add_column("Tamanho", justify="right")
            t.add_column("Path")

            for e in entries:
                t.add_row(
                    e["dataset"],
                    e["type"],
                    e.get("partition", "—"),
                    f"{e['size'] / 2**20:.1f} MB",
                    e["url"],
                )
            console.print(t)
            console.print(
                f"\n[bold]Total:[/bold] {len(entries)} arquivos, "
                f"{total_size / 2**30:.2f} GB"
            )
            if listing_errors:
                console.print(
                    f"[red]{len(listing_errors)} dataset(s) sem listagem:[/red]"
                )
                for eid, emsg in listing_errors:
                    console.print(f"  {eid}: {emsg}")
                raise typer.Exit(1)
            return

        if not force:
            # O arquivo foi para o acervo remoto e só o manifesto lateral ficou:
            # com o mesmo tamanho da listagem, já está baixado, sem abrir
            # conexão (o host consultaria SIZE/MDTM de cada um).
            entries, ja_baixadas = _drop_entries_proved_by_sidecar(
                entries, output, frozenset(decididas_pelo_banco)
            )
            if ja_baixadas:
                logger.info(
                    "%d entrada(s) já baixada(s) (manifesto lateral confere com a "
                    "listagem, arquivo fora do disco); %d a baixar",
                    ja_baixadas,
                    len(entries),
                )
        if force:
            downloaded, total, errors = fetcher_app.download_datasets(
                entries, output, workers=threads, force=True
            )
        else:
            downloaded, total, errors = fetcher_app.download_datasets(
                entries, output, workers=threads
            )
        console.print(
            f"\n[green]Concluído:[/green] {downloaded}/{total} arquivo(s) baixado(s)."
        )
        errors = [*listing_errors, *errors]
        if errors:
            console.print(f"[red]{len(errors)} erro(s):[/red]")
            for eid, emsg in errors:
                console.print(f"  {eid}: {emsg}")
        exit_code = sync_exit_code(downloaded, errors)

        if convert:
            try:
                from datasus_fetcher import _HAS_ANALYTICS, convert_directory

                if not _HAS_ANALYTICS:
                    raise ImportError
            except ImportError:
                console.print(
                    "[red]Erro:[/red] --convert requer extras de análise: "
                    "quantilica install datasus --extra analysis"
                )
                raise typer.Exit(1) from None

            if parquet_dir is not None:
                console.print(
                    "[yellow]Aviso:[/yellow] A flag '--parquet-dir' está depreciada. "
                    "Use 'quantilica datasus convert' ou 'pipeline' para o Lake."
                )
            parquet_out = parquet_dir or output
            console.print(Rule("[bold]Conversão para Parquet[/bold]"))
            convert_directory(
                output,
                parquet_out,
                target_format="parquet",
                workers=threads,
            )
            console.print(
                f"[green]✓[/green] Parquet salvo em [bold]{parquet_out}[/bold]"
            )

    except KeyboardInterrupt:
        console.print("[yellow]Download cancelado pelo usuário.[/yellow]")
        raise typer.Exit(code=130) from None

    # Erros de arquivo nunca saem como sucesso (a conversão acima já rodou com o
    # que baixou).
    if exit_code:
        raise typer.Exit(exit_code)


@app.command("decompress")
def cmd_decompress(
    input: Annotated[
        Path,
        typer.Option(
            "-i", "--input", help="Arquivo .dbc ou diretório com arquivos .dbc"
        ),
    ],
    output: Annotated[
        Path | None,
        typer.Option("-o", "--output", help="Destino do arquivo ou diretório .dbf"),
    ] = None,
    workers: Annotated[
        int, typer.Option("--workers", help="Workers para conversão de pastas")
    ] = 4,
    verbose: Annotated[bool, typer.Option("--verbose", help="Logs detalhados")] = False,
) -> None:
    """Descompactar arquivo ou pasta .dbc para .dbf nativamente."""
    setup_rich_logging(verbose, console=console)
    if input.is_dir():
        try:
            from datasus_fetcher.wrangling import convert_directory
        except ImportError:
            console.print(
                "[red]Erro:[/red] a descompressão de pastas requer extras de "
                "análise: quantilica install datasus --extra analysis"
            )
            raise typer.Exit(1) from None

        out_dir = output or input
        convert_directory(input, out_dir, target_format="dbf", workers=workers)
        console.print(
            f"[green]✓[/green] Descompressão concluída em [bold]{out_dir}[/bold]"
        )
    else:
        from datasus_fetcher import decompress_dbc

        dest = decompress_dbc(input, output)
        console.print(f"[green]✓[/green] Descompactado para [bold]{dest}[/bold]")


def convert(
    input_dir: Path,
    lake_dir: Path,
    *,
    dataset: list[str] | None = None,
    force: bool = False,
) -> Any:
    """Converte arquivos brutos do DATASUS (.dbc/.dbf) para o lake Hive (Parquet)."""
    try:
        from datasus_fetcher import lake
    except ImportError as exc:
        raise ImportError(
            "Conversão para o lake requer o extra 'analysis'. "
            "Instale com: quantilica install datasus --extra analysis"
        ) from exc

    return lake.converter.convert(input_dir, lake_dir, datasets=dataset, force=force)


fetcher_app.command_convert(convert)
fetcher_app.command_pipeline(convert)


@app.command("archive")
def cmd_archive(
    archive_data_dir: Annotated[
        Path,
        typer.Option(
            "--archive-data-dir",
            help="Diretório para onde mover arquivos antigos",
        ),
    ],
    output: Annotated[
        Path, typer.Option("-o", "--output", help="Diretório de dados fonte")
    ] = _DEFAULT_OUTPUT,
    verbose: Annotated[bool, typer.Option("--verbose", help="Logs detalhados")] = False,
) -> None:
    """Mover arquivos desatualizados para diretório de arquivo."""
    setup_rich_logging(verbose, console=console)
    for datasetdir in output.iterdir():
        for datepartitiondir in datasetdir.iterdir():
            for file in get_files_metadata(datepartitiondir):
                if not file.is_most_recent:
                    rel = file.filepath.relative_to(output)
                    dest = archive_data_dir / rel
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    shutil.move(file.filepath, dest)
