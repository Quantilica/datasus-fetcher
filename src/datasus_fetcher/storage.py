import datetime as dt
import json
import re
from collections.abc import Generator, Mapping
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

from quantilica.core.dates import year_month_partition
from quantilica.core.exceptions import ParseError
from quantilica.core.files import is_complete_file
from quantilica.core.storage import (
    BaseDataRepository,
    build_stamped_filename,
)
from quantilica.core.sync import (
    IncrementalSyncStrategy,
    RemoteStat,
    is_manifest_valid,
)

__all__ = [
    "DataPartition",
    "File",
    "DataRepository",
    "RemoteFile",
    "get_data_filepath",
    "get_file_metadata",
    "get_filename",
    "get_manifest_path",
    "get_partition_dir",
    "is_cached_download",
    "is_manifest_valid",
    "sidecar_proves_download",
]

from . import logger


@dataclass
class File:
    """Data class representing a local file with its metadata."""

    filepath: Path
    dataset: str
    partition: str
    date: dt.date
    extension: str
    size: int
    is_most_recent: bool = False


@dataclass
class DataPartition:
    """Data class representing a partition in DATASUS datasets."""

    uf: str | None = None
    year: int | None = None
    month: int | None = None
    version: str | None = None

    def __str__(self) -> str:
        uf, year, month = self.uf, self.year, self.month
        match (uf, year, month):
            case (None, int(), None):
                partition = f"{year}"
            case (str(), None, None):
                partition = f"{uf}"
            case (str(), int(), None):
                partition = f"{year}-{uf}"
            case (str(), int(), int()):
                partition = f"{year}{month:02}-{uf}"
            case _:
                partition = ""
        if version := self.version:
            partition = f"{partition}-{version}" if partition else version
        return partition.lower()


@dataclass
class RemoteFile:
    """Data class representing a remote file on DATASUS FTP."""

    filename: str
    full_path: str
    datetime: dt.datetime
    extension: str
    size: int
    dataset: str
    preliminary: bool = False
    partition: DataPartition = field(default_factory=DataPartition)


def get_partition_dir(remote_file: RemoteFile) -> str:
    """Returns the partition directory string (``YYYY`` or ``YYYYMM``).

    Args:
        remote_file (RemoteFile): The remote file to get the partition directory for.

    Returns:
        str: The partition directory string.
    """
    year = remote_file.partition.year
    if year is None:
        return ""
    return year_month_partition(year, remote_file.partition.month)


def get_filename(remote_file: RemoteFile) -> str:
    """Returns ``{dataset}[_{partition}]@{YYYYMMDD}.{ext}`` filename.

    Args:
        remote_file (RemoteFile): The remote file to generate the filename for.

    Returns:
        str: The generated filename.
    """
    dataset = remote_file.dataset
    partition = str(remote_file.partition)
    slug = "preliminar" if remote_file.preliminary else None
    return build_stamped_filename(
        dataset,
        partition,
        slug,
        ext=remote_file.extension,
        timestamp=remote_file.datetime.date(),
    )


def get_data_filepath(data_dir: Path | str, remote_file: RemoteFile) -> Path:
    """Returns the absolute path where ``remote_file`` should be stored.

    Args:
        data_dir (Path | str): The base directory for storing data.
        remote_file (RemoteFile): The remote file to get the storage path for.

    Returns:
        Path: The absolute path for the file.
    """
    dataset = remote_file.dataset
    partition_dir = get_partition_dir(remote_file)
    filename = get_filename(remote_file)
    base = Path(data_dir) / dataset
    if partition_dir:
        return base / partition_dir / filename
    return base / filename


def get_manifest_path(target_path: Path) -> Path:
    """Returns the sidecar manifest path for a downloaded file.

    Matches the convention used by ``DownloadManifest.write_json``: the
    manifest lives next to the file with a ``.manifest.json`` suffix.

    Args:
        target_path (Path): Path of the downloaded data file.

    Returns:
        Path: The corresponding manifest sidecar path.
    """
    return target_path.with_suffix(target_path.suffix + ".manifest.json")


_SHA256_RE = re.compile(r"[0-9a-fA-F]{64}")

# Deslocamento do fuso do servidor do FTP em relação ao UTC: o ``LIST`` mostra a
# hora local (UTC-3, sem fuso explícito) e o ``fetched_at`` do manifesto é UTC.
SERVER_UTC_OFFSET = dt.timedelta(hours=-3)


def sidecar_proves_download(
    target_path: Path,
    expected_size: int,
    *,
    remote_datetime: dt.datetime | None = None,
    remote_path: str | None = None,
) -> bool:
    """Returns True if the sidecar manifest alone proves the file was downloaded.

    The collection ships downloaded files to a remote store and deletes the
    local copy, leaving only ``<file>.manifest.json``. When the data file is
    absent, that sidecar is accepted as proof, compared with what the FTP
    *listing* already brought (no extra connection):

    - the manifest is a readable JSON object with a SHA-256 (64 hex digits)
      and an integer ``size_bytes`` equal to ``expected_size`` (a size of
      zero is "unknown": the listing parser also yields 0 on failure);
    - when ``remote_path`` is given, the manifest ``url`` points to that same
      remote file (it guards against two remote files sharing a local name);
    - when ``remote_datetime`` is given, the listing time must not be later
      than the manifest ``fetched_at`` (UTC) shifted to the server's local
      time (:data:`SERVER_UTC_OFFSET`, UTC-3): otherwise the file changed after
      it was downloaded, within the same ``@YYYYMMDD`` day;
    - when the manifest records ``metadata.remote_datetime`` (older
      ``download_data`` runs do), it must be readable and not older than the
      listing's ``remote_datetime``. Both must be naive local times from the
      FTP ``LIST`` (the server lists in local time, while ``MDTM`` answers in
      UTC); a value with a timezone comes from another source, the clocks are
      not comparable and the answer is "download".

    The remote *date* is carried by the target path itself: the stored name is
    ``<name>@YYYYMMDD.<ext>`` with the date of the listing at download time. If
    the date of the file on the server changes, the destination path changes
    too (a new ``@YYYYMMDD``), the sidecar of the new path does not exist and
    the file is downloaded anyway. The date has day granularity, as for a
    file that is present: a same-day edit with the same size is not seen.

    Any doubt (unreadable manifest, different size, missing field, newer
    date) returns False, which means "download".

    Args:
        target_path (Path): Local path where the data file would be stored.
        expected_size (int): Size (bytes) reported by the remote listing.
        remote_datetime (datetime | None): Date and time of the remote file in
            the listing.
        remote_path (str | None): Remote path of the file in the listing.

    Returns:
        bool: True when the download can be skipped without any connection.
    """
    if isinstance(expected_size, bool) or not isinstance(expected_size, int):
        return False
    if expected_size <= 0:
        return False
    try:
        payload = json.loads(get_manifest_path(target_path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False
    if not isinstance(payload, dict):
        return False
    sha256 = payload.get("sha256")
    size_bytes = payload.get("size_bytes")
    if not isinstance(sha256, str) or not _SHA256_RE.fullmatch(sha256):
        return False
    if isinstance(size_bytes, bool) or size_bytes != expected_size:
        return False
    if remote_path:
        url = payload.get("url")
        if not isinstance(url, str):
            return False
        if urlsplit(url).path.lstrip("/") != remote_path.lstrip("/"):
            return False
    if remote_datetime is not None:
        # Brecha do mesmo dia: o nome só tem a data (dia). Se a listagem é
        # POSTERIOR ao momento em que o manifesto foi gravado, o arquivo mudou
        # depois do download. ``fetched_at`` é UTC; a listagem é hora local do
        # servidor (naive), então ``fetched_at`` vai para essa hora antes.
        if remote_datetime.tzinfo is not None:
            return False
        fetched = payload.get("fetched_at")
        if not isinstance(fetched, str):
            return False
        try:
            fetched_at = dt.datetime.fromisoformat(fetched.replace("Z", "+00:00"))
        except ValueError:
            return False
        if fetched_at.tzinfo is None:
            return False
        fetched_local = (fetched_at + SERVER_UTC_OFFSET).replace(tzinfo=None)
        if remote_datetime > fetched_local:
            return False
    metadata = payload.get("metadata")
    if isinstance(metadata, dict) and metadata.get("remote_datetime"):
        try:
            recorded = dt.datetime.fromisoformat(str(metadata["remote_datetime"]))
        except ValueError:
            return False
        if remote_datetime is not None:
            # O LIST do FTP dá a hora LOCAL do servidor (sem fuso); o MDTM
            # responde em UTC. Só se compara hora sem fuso com hora sem fuso
            # (as duas vindas do LIST). Qualquer valor com fuso é de outra
            # origem e o relógio não é comparável: na dúvida, baixa.
            if recorded.tzinfo is not None or remote_datetime.tzinfo is not None:
                return False
            if remote_datetime > recorded:
                return False
    return True


def is_cached_download(
    target_path: Path,
    expected_size: int,
    manifest_path: Path | None = None,
    *,
    remote_datetime: dt.datetime | None = None,
    remote_path: str | None = None,
) -> bool:
    """Returns True if ``target_path`` is already downloaded and consistent.

    Incremental check delegating the skip decision to the canonical
    ``quantilica.core.sync`` policy:

    - the data file exists locally and its byte size matches the remote
      ``expected_size``;
    - ``IncrementalSyncStrategy(policy="strict_manifest")`` confirms the
      sidecar manifest exists and matches the artifact on disk (SHA-256
      integrity provenance preserved from the original download).

    Downloads performed through ``FtpClient.download_with_manifest`` always
    produce the sidecar manifest, so files with the data present and no
    manifest are freed downloads and will be re-fetched for provenance
    completeness.

    When the data file is *absent* (the collection ships it to a remote store
    and keeps only the sidecar), the sidecar alone is the proof, see
    :func:`sidecar_proves_download`: same size as the listing and a readable,
    consistent manifest means "already downloaded", with no connection. A
    present file is judged only by the rules above.

    Args:
        target_path (Path): Local path where the file would be stored.
        expected_size (int): Size (bytes) reported by the remote listing.
        manifest_path (Path | None): Manifest sidecar path; defaults to
            ``target_path + '.manifest.json'``. Only used when it differs
            from the canonical sidecar path computed by the strategy.
        remote_datetime (datetime | None): Date and time of the remote file
            in the listing (used for the sidecar proof).
        remote_path (str | None): Remote path of the file in the listing
            (used for the sidecar proof).

    Returns:
        bool: True when the download can be skipped (cached and valid).
    """
    if manifest_path is None:
        manifest_path = get_manifest_path(target_path)
    if not target_path.exists() and manifest_path == get_manifest_path(target_path):
        return sidecar_proves_download(
            target_path,
            expected_size,
            remote_datetime=remote_datetime,
            remote_path=remote_path,
        )
    strategy = IncrementalSyncStrategy(policy="strict_manifest")
    sidecar_path = get_manifest_path(target_path)
    if manifest_path == sidecar_path:
        skipped = strategy.should_skip(
            target_path,
            remote_stat=RemoteStat(size=expected_size),
        )
    else:
        skipped = is_manifest_valid(manifest_path)
    return is_complete_file(target_path, expected_size) and skipped


class DataRepository(BaseDataRepository):
    """Manages local storage for DATASUS files using LocalStorage."""

    def __init__(self, root: Path | str):
        """Initializes the DataRepository.

        Args:
            root (Path | str): The root directory for local storage.
        """
        super().__init__(root)

    def path_for_entry(
        self,
        entry: Mapping[str, Any],
        *,
        last_modified: dt.date | dt.datetime | None = None,
        precision: str = "date",
        subdir_by_year: bool = False,
    ) -> Path:
        """Compute the destination path for a dataset entry with timestamp fallback.

        If last_modified is None, uses today's date as fallback to ensure
        all files get an @YYYYMMDD stamp (A7 archetype compliance).

        Args:
            entry: Mapping containing metadata (group, id, ext, year, etc.).
            last_modified: The last modified timestamp to stamp, or None.
            precision: The timestamp precision ("date" or "datetime").
            subdir_by_year: If True and year is present, place under
                ``{dataset_id}/{year}/``.

        Returns:
            Path: The computed local path under the storage root.
        """
        # Fallback to today's date when last_modified is None
        timestamp = last_modified or dt.date.today()
        return super().path_for_entry(
            entry,
            last_modified=timestamp,
            precision=precision,  # type: ignore[arg-type]
            subdir_by_year=subdir_by_year,
        )


def get_file_metadata(file: Path) -> File:
    """Parses a ``{dataset}[_{partition}]@{YYYYMMDD}.{ext}`` filename.

    Args:
        file (Path): The file path to parse.

    Returns:
        File: The file metadata.

    Raises:
        ValueError: If the filename is missing the '@' separator.
    """
    stem = file.stem
    base, sep, file_date_str = stem.rpartition("@")
    if not sep:
        raise ValueError(f"Filename missing '@' separator: {file.name}")
    if "_" in base:
        dataset, partition = base.split("_", 1)
    else:
        dataset, partition = base, ""
    extension = file.suffix
    file_date = dt.datetime.strptime(file_date_str, "%Y%m%d").date()
    size = file.stat().st_size
    return File(
        filepath=file,
        size=size,
        dataset=dataset,
        partition=partition,
        date=file_date,
        extension=extension,
    )


def get_files_metadata(dirpath: Path) -> Generator[File, None, None]:
    """Yields metadata for all files in a directory.

    Args:
        dirpath (Path): The directory path to scan.

    Yields:
        Generator[File, None, None]: A generator of File objects.
    """
    files = {}
    for f in dirpath.glob("*.*"):
        try:
            file = get_file_metadata(f)
        except (ValueError, ParseError):
            logger.warning("Skipping file %s", f.name)
            continue
        if file.partition not in files:
            files[file.partition] = []
        files[file.partition].append(file)
    for partition in files:
        partition_files_sorted = sorted(
            files[partition],
            key=lambda f: f.filepath.name,
        )
        n_files_partition_sorted = len(partition_files_sorted)
        for i, file in enumerate(partition_files_sorted, 1):
            file.is_most_recent = i == n_files_partition_sorted
            yield file
