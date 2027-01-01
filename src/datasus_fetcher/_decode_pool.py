"""Decodificação paralela dos membros de um período (um ``.dbc``/``.dbf`` por UF).

O :class:`~datasus_fetcher.lake.LakeConverter` decodifica cada bruto do período para
um Parquet temporário e só depois entrega os temporários ao escritor do lake. Aqui
fica o que decodifica vários brutos ao mesmo tempo, sem mudar o que cada um produz:

- **Processos, não threads.** A leitura do DBF pelo ``fastdbf`` (``to_arrow``) segura
  o GIL, e é a maior fatia do tempo de um membro; threads não adiantam. O resultado
  de cada membro já chegava ao escritor por arquivo temporário, que é também a forma
  de devolvê-lo ao processo principal. Os processos são ``subprocess`` com um
  protocolo de uma linha JSON por membro (não ``multiprocessing``): não reexecutam o
  ``__main__`` de quem chamou, não dependem de ele ter a guarda ``if __name__``, e
  morrem sozinhos se o processo principal morrer (o ``stdin`` fecha).
- **Memória limitada.** O pico de um membro é de cerca de 4x o tamanho do ``.dbf``
  (medido: 485 MB de ``.dbf`` -> 2,5 GB; 1,9 GB -> 7,9 GB). O agendador só admite um
  membro quando a soma das estimativas dos que estão em andamento cabe no teto; um
  membro maior que o teto roda sozinho. O teto padrão é o custo do maior membro do
  período mais ``HEADROOM_BYTES``, de modo que o pico do conjunto fica perto do que
  o processo já tinha decodificando o maior membro sozinho.
- **Mesma ordem, mesmos bytes.** Cada membro é decodificado pela mesma função de antes
  (:func:`decode_frame`) e gravado do mesmo jeito; o que muda é só quantos ficam em
  andamento. A ordem em que o escritor recebe os membros não depende da ordem em que
  terminaram.
"""

from __future__ import annotations

import json
import logging
import os
import queue
import struct
import subprocess
import sys
import threading
import time
from collections.abc import Callable, Iterator, Sequence
from concurrent.futures import FIRST_COMPLETED, Future, ThreadPoolExecutor, wait
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import IO, TYPE_CHECKING, Any, Protocol

from datasus_fetcher import reader

if TYPE_CHECKING:
    import polars as pl

logger = logging.getLogger(__name__)

#: Quantos membros decodificam ao mesmo tempo (``1`` mantém o comportamento serial).
WORKERS_ENV = "DATASUS_DECODE_WORKERS"
#: Teto, em MB, da soma das estimativas de pico dos membros em andamento. Sem valor
#: (ou ``0``) vale o automático: custo do maior membro + ``HEADROOM_BYTES``.
MEMORY_ENV = "DATASUS_DECODE_MEMORY_MB"

#: Folga mínima, em MB, que deve sobrar no cgroup (ou na máquina) depois de um membro
#: a mais entrar; valor negativo desliga a verificação (só o teto local vale).
MARGIN_ENV = "DATASUS_DECODE_MARGIN_MB"
DEFAULT_MARGIN_BYTES = 3072 * 2**20
#: De quanto em quanto tempo a folga é lida de novo enquanto um membro espera.
GATE_POLL_SECONDS = 5.0
#: Quanto o membro que só cabe em memória espera, com o pool vazio, a folga de memória
#: cobrir o pico dele; depois roda mesmo assim.
IN_MEMORY_WAIT_SECONDS = 30 * 60
#: Parte da estimativa dos membros em andamento que ainda não aparece no cgroup
#: (eles crescem até o pico), descontada da folga ao admitir mais um.
IN_FLIGHT_SHARE = 0.5
#: Folga, sobre o pico do maior membro, que o automático deixa para os outros.
HEADROOM_BYTES = 1536 * 2**20
#: Pico estimado de um membro decodificado em fluxo (``stream_member_parquet``):
#: ``BASE_BYTES + BYTES_PER_CELL * células do maior pedaço lido de uma vez``. Medido
#: em 2026-12: SIA-PA de 5,3 milhões de linhas por 61 campos, 1,2 GB; SINAN-DENG de
#: 6,6 milhões por 122, 2,3 GB; os dois com o mesmo Parquet de antes (que passava de
#: 8 GB e de 16 GB). O pico não cresce com o tamanho do ``.dbf``.
BASE_BYTES = 400 * 2**20
BYTES_PER_CELL = 170
#: Pico do membro inteiro no caminho em memória (``decode_frame``), que só um membro de
#: pedaços com tipos concretos diferentes toma: ``BASE_BYTES + max(MEMORY_PEAK_FACTOR *
#: tamanho do .dbf, MEMORY_BYTES_PER_CELL * células do membro)``. Medido em 2026-12
#: (pico do ``write_member_parquet(decode_frame(...))``): SINAN-VIOL 2024, 333 MB de
#: ``.dbf`` e 98 M de células, 2,8 GB; CNES-PF-SP, 294 MB e 54 M, 2,1 GB; SIH-RD-SP,
#: 149 MB e 25 M, 1,1 GB; SIM-DO 2024, 716 MB e 133 M, 3,0 GB; SINAN-DENG 2019, 481 MB
#: e 187 M, 4,4 GB; SINASC 2024, 510 MB e 146 M, 3,5 GB (de 4,1 a 9,1 vezes o ``.dbf``,
#: de 20 a 35 bytes por célula; os maiores, SIA-PA e SINAN-DENG de 2 GB de ``.dbf``,
#: passam de 8 e de 16 GB). Fica acima de todas as medidas.
MEMORY_PEAK_FACTOR = 9
MEMORY_BYTES_PER_CELL = 35
#: Sem o cabeçalho (ou fora do fluxo), o pico do quadro inteiro: ``BASE_BYTES +
#: PEAK_FACTOR * tamanho do .dbf``, que subestima os membros de muitas colunas curtas.
PEAK_FACTOR = 4.5
#: Abaixo deste total de ``.dbf`` a ``spawn`` dos processos custa mais do que ganha.
MIN_PARALLEL_BYTES = 64 * 2**20
MB = 2**20
#: Quem decodifica um membro de pico estimado acima disto sai depois dele.
RECYCLE_BYTES = 1024 * 2**20
#: Na falta do cabeçalho, o ``.dbc`` descomprime em torno de 12x (sia-pa: 11x).
DBC_RATIO = 12
#: Acima disto o número do cabeçalho não é de um DBF (o maior bruto tem poucos GB).
MAX_DBF_BYTES = 16 * 2**30

LogRecord = tuple[int, str, str]

#: Resposta de um processo-filho que parou ao ver que o membro só cabe no caminho em
#: memória (não é um erro de decodificação: o pool refaz o pedido).
NEEDS_MEMORY = "\x00needs-memory"


def default_workers() -> int:
    """Concorrência padrão: metade dos núcleos, no máximo 4."""
    return max(1, min(4, (os.cpu_count() or 2) // 2))


def configured_workers() -> int:
    """Concorrência de ``DATASUS_DECODE_WORKERS`` (ausente ou inválida: o padrão)."""
    raw = os.environ.get(WORKERS_ENV, "").strip()
    if not raw:
        return default_workers()
    try:
        return max(1, int(raw))
    except ValueError:
        logger.warning("%s=%r não é um inteiro; usando o padrão", WORKERS_ENV, raw)
        return default_workers()


def configured_budget() -> int | None:
    """Teto de memória pedido em ``DATASUS_DECODE_MEMORY_MB`` (bytes), ou ``None``."""
    raw = os.environ.get(MEMORY_ENV, "").strip()
    if not raw:
        return None
    try:
        megabytes = int(raw)
    except ValueError:
        logger.warning("%s=%r não é um inteiro; usando o automático", MEMORY_ENV, raw)
        return None
    return megabytes * 2**20 if megabytes > 0 else None


def configured_margin() -> int | None:
    """Folga de ``DATASUS_DECODE_MARGIN_MB`` (bytes); ``None`` desliga a verificação."""
    raw = os.environ.get(MARGIN_ENV, "").strip()
    if not raw:
        return DEFAULT_MARGIN_BYTES
    try:
        megabytes = int(raw)
    except ValueError:
        logger.warning("%s=%r não é um inteiro; usando o padrão", MARGIN_ENV, raw)
        return DEFAULT_MARGIN_BYTES
    return megabytes * 2**20 if megabytes >= 0 else None


def _read_int(path: Path) -> int | None:
    try:
        text = path.read_text().strip()
        return int(text)
    except (OSError, ValueError):  # ausente, ilegível ou "max" (sem limite)
        return None


def _stat_value(path: Path, key: str) -> int:
    try:
        for line in path.read_text().splitlines():
            name, _, value = line.partition(" ")
            if name == key:
                return int(value)
    except (OSError, ValueError):
        pass
    return 0


def cgroup_headroom(
    proc_root: Path = Path("/proc"), cgroup_root: Path = Path("/sys/fs/cgroup")
) -> int | None:
    """Memória que ainda cabe sob o limite mais apertado do cgroup deste processo.

    Sobe do cgroup do processo (``/proc/self/cgroup``) até a raiz e, onde há
    ``memory.max`` numérico, toma ``max - uso``; vale o menor. O uso é
    ``memory.current`` sem o cache de arquivos que o núcleo devolve sob pressão
    (``inactive_file`` de ``memory.stat``; páginas sujas e ativas não contam como
    folga): ler o HD enche o cache até o limite sem
    que isso seja falta de memória. ``None`` se não há cgroup v2 ou limite.
    """
    try:
        lines = (proc_root / "self" / "cgroup").read_text().splitlines()
    except OSError:
        return None
    relative = next((ln[3:] for ln in lines if ln.startswith("0::")), None)
    if relative is None:
        return None
    best: int | None = None
    node = cgroup_root / relative.strip("/")
    while True:
        limit = _read_int(node / "memory.max")
        current = _read_int(node / "memory.current")
        if limit is not None and current is not None:
            stat = node / "memory.stat"
            cache = _stat_value(stat, "inactive_file")
            room = limit - max(0, current - cache)
            best = room if best is None else min(best, room)
        if node == cgroup_root or node.parent == node:
            return best
        node = node.parent


def meminfo_available(proc_root: Path = Path("/proc")) -> int | None:
    """``MemAvailable`` da máquina (bytes), ou ``None`` se ilegível."""
    try:
        for line in (proc_root / "meminfo").read_text().splitlines():
            if line.startswith("MemAvailable:"):
                return int(line.split()[1]) * 1024
    except (OSError, ValueError, IndexError):
        pass
    return None


def memory_headroom() -> int | None:
    """Folga de memória agora: o menor entre o cgroup e ``MemAvailable``."""
    values = [v for v in (cgroup_headroom(), meminfo_available()) if v is not None]
    return min(values) if values else None


def estimate_dbf_bytes(path: Path) -> int:
    """Tamanho do ``.dbf`` do membro, sem descomprimir.

    O cabeçalho do ``.dbc`` guarda os mesmos campos do ``.dbf`` (registros, tamanho do
    cabeçalho e do registro), então o tamanho descomprimido é exato.
    """
    size = path.stat().st_size
    if path.suffix.lower() != ".dbc":
        return size
    try:
        with open(path, "rb") as src:
            head = src.read(12)
        records = struct.unpack("<I", head[4:8])[0]
        header_len, record_len = struct.unpack("<HH", head[8:12])
    except (OSError, struct.error):
        return size * DBC_RATIO
    estimate = header_len + records * record_len
    # Um cabeçalho que não é de DBF (arquivo corrompido) dá um número sem sentido.
    if header_len < 32 or record_len < 1 or estimate > MAX_DBF_BYTES:
        return size * DBC_RATIO
    return estimate


def _header_counts(path: Path) -> tuple[int, int, int] | None:
    """``(registros, campos, bytes do registro)`` do cabeçalho, ou ``None``."""
    try:
        with open(path, "rb") as src:
            head = src.read(12)
        records = struct.unpack("<I", head[4:8])[0]
        header_len, record_len = struct.unpack("<HH", head[8:12])
    except (OSError, struct.error):
        return None
    if header_len < 33 or record_len < 1:
        return None
    return records, (header_len - 33) // 32, record_len


def estimate_piece_cells(path: Path) -> int:
    """Células (registros x campos) do maior pedaço que o leitor lê de uma vez.

    O ``fastdbf`` e o Polars gastam memória por célula (campos curtos custam o mesmo
    que longos), e o leitor lê o ``.dbf`` em pedaços de ``DBF_CHUNK_BYTES`` (o arquivo
    inteiro quando cabe em dois). Devolve 0 se o cabeçalho não permite saber.
    """
    counts = _header_counts(path)
    if counts is None:
        return 0
    records, fields, record_len = counts
    whole = records * record_len
    chunk = reader.DBF_CHUNK_BYTES
    rows = records if whole <= 2 * chunk else max(1, chunk // record_len)
    return rows * fields


def estimate_member_cells(path: Path) -> int:
    """Células (registros x campos) do membro inteiro, ou 0 sem o cabeçalho."""
    counts = _header_counts(path)
    return 0 if counts is None else counts[0] * counts[1]


def estimate_peak_bytes(
    dbf_bytes: int, piece_cells: int = 0, member_cells: int | None = None
) -> int:
    """Pico de memória estimado de um membro.

    Com ``piece_cells`` (ver :func:`estimate_piece_cells`) vale o modelo do fluxo; sem
    ele, o do quadro inteiro, proporcional ao ``.dbf``. ``member_cells`` (``0`` se o
    cabeçalho não diz) pede o caminho em memória, em que o membro inteiro vira um
    DataFrame: vale o maior entre o modelo do ``.dbf`` e o das células do membro.
    """
    if member_cells is not None:
        whole = BASE_BYTES + max(
            int(MEMORY_PEAK_FACTOR * dbf_bytes), MEMORY_BYTES_PER_CELL * member_cells
        )
        # Também decodifica pedaço a pedaço, então nunca custa menos que o fluxo.
        return max(whole, BASE_BYTES + BYTES_PER_CELL * piece_cells)
    if piece_cells > 0:
        return BASE_BYTES + BYTES_PER_CELL * piece_cells
    return BASE_BYTES + int(PEAK_FACTOR * dbf_bytes)


def decode_frame(path: Path, dataset_id: str) -> pl.DataFrame:
    """Rows of one raw DBC/DBF, cleaned and with lowercase column names."""
    if path.suffix.lower() == ".dbc":
        return reader.read_dbc(path, clean=True, dataset=dataset_id, lowercase=True)
    return reader.read_dbf(
        path,
        transform=lambda f, ds=dataset_id: reader.wrangle_datasus(
            f, dataset=ds, lowercase=True
        ),
    )


def write_member_parquet(frame: pl.DataFrame, out: Path) -> None:
    """Grava o membro decodificado como Parquet temporário."""
    frame.write_parquet(out, compression="lz4")


def _member_frames(path: Path, dataset_id: str) -> Iterator[pl.DataFrame]:
    """Os pedaços limpos do membro (o que ``decode_frame`` junta)."""
    if path.suffix.lower() == ".dbc":
        return reader.iter_dbc_frames(path, dataset=dataset_id, lowercase=True)
    return reader.iter_dbf_frames(
        path,
        transform=lambda f, ds=dataset_id: reader.wrangle_datasus(
            f, dataset=ds, lowercase=True
        ),
    )


class _SchemaDrift(Exception):  # noqa: N818
    """Um pedaço do membro tem tipos diferentes dos do primeiro."""


#: Resultados de :func:`stream_member`.
STREAMED = "streamed"
EMPTY = "empty"
DRIFT = "drift"


def null_column_types(path: Path, dataset_id: str, columns: Sequence[str]) -> dict:
    """O tipo que o leitor dá a ``columns`` quando elas têm valores, pelo cabeçalho.

    Um pedaço lido pelo dbfread em que uma coluna não tem valor nenhum (``D`` só de
    ``********``, ``N`` só de brancos) sai com o tipo ``Null``, e o mesmo campo num
    pedaço lido pelo ``fastdbf`` sai tipado. O tipo vem do cabeçalho do ``.dbc`` ou
    ``.dbf`` (os descritores estão sem compressão nos dois) e é o que
    ``wrangle_datasus`` dá a uma linha toda nula com os tipos do campo
    (``_empty_frame``, os mesmos que o ``fastdbf`` e ``_exact_decimals`` produzem), de
    modo que o dataset (código, data, contagem) é levado em conta. Sem o cabeçalho
    (ou se a limpeza recusar a linha) devolve ``{}``: as colunas ficam como estão e a
    divergência de tipo vira o caminho em memória.
    """
    import polars as pl

    try:
        empty = reader._empty_frame(path)
        probe = pl.DataFrame({c: [None] for c in empty.columns}, schema=empty.schema)
        probe = probe.with_columns(pl.lit(False).alias("_deleted"))
        typed = reader.wrangle_datasus(probe, dataset=dataset_id, lowercase=True)
    except Exception as exc:
        logger.debug("decode: sem tipos do cabeçalho de %s (%s)", path.name, exc)
        return {}
    return {
        c: typed.schema[c]
        for c in columns
        if c in typed.schema and typed.schema[c] != pl.Null
    }


def stream_member(path: Path, dataset_id: str, out: Path) -> str:
    """Grava o Parquet temporário do membro sem juntar o arquivo na memória.

    Os pedaços de ``decode_frame`` vão para o escritor um de cada vez
    (``sink_parquet`` sobre uma fonte que os gera), em vez de todos juntos num
    DataFrame: o pico de memória deixa de crescer com o tamanho do ``.dbf`` (um membro
    de 6,5 milhões de linhas por 122 colunas passava de 12 GB) e fica em torno de um
    pedaço mais um grupo de linhas. O arquivo tem os mesmos bytes que
    ``write_member_parquet(decode_frame(...))``.

    Uma coluna ``Null`` (sem nenhum valor no pedaço, lido pelo dbfread) junto de outra
    tipada não é divergência: o ``pl.concat(..., how="diagonal_relaxed")`` do caminho
    em memória dá a ela o tipo da outra, e aqui o pedaço ``Null`` é convertido ao tipo
    do esquema. Se o primeiro pedaço é que tem a coluna ``Null``, o esquema do arquivo
    usa o tipo que o cabeçalho dá ao campo (:func:`null_column_types`), e a coluna que
    chega ao fim sem nenhum valor volta a ``Null`` (como no caminho em memória, onde
    nenhum pedaço a tipava).

    Devolve ``STREAMED``; ``EMPTY``, sem deixar arquivo, quando o membro não tem
    registros; ou ``DRIFT``, também sem arquivo, quando os pedaços têm tipos concretos
    diferentes (a união dos tipos só se conhece depois de ler todos). O chamador usa
    então o caminho em memória. Um erro de leitura ou de conversão do membro é
    levantado como seria nesse caminho.
    """
    import polars as pl
    from polars.io.plugins import register_io_source

    frames = _member_frames(path, dataset_id)
    try:
        first = next(frames, None)
        if first is None:
            return EMPTY
        # Pedaços lidos adiante só para saber se a coluna ``Null`` do primeiro ganha
        # tipo; sem segundo pedaço o arquivo fica como o do caminho em memória.
        held = [first]
        nulls = [c for c, t in first.schema.items() if t == pl.Null]
        hints: dict = {}
        if nulls:
            second = next(frames, None)
            if second is not None:
                held.append(second)
                hints = null_column_types(path, dataset_id, nulls)
        schema = pl.Schema({**first.schema, **hints})
        # Colunas que o esquema tipou só pelo cabeçalho e ainda não viram valor.
        unseen = set(hints)
        failure: list[BaseException] = []

        def conform(frame: pl.DataFrame) -> pl.DataFrame:
            unseen.difference_update(c for c, t in frame.schema.items() if t != pl.Null)
            casts = {
                c: schema[c]
                for c, t in frame.schema.items()
                if t == pl.Null and c in schema and schema[c] != pl.Null
            }
            if casts:
                frame = frame.with_columns(pl.col(c).cast(t) for c, t in casts.items())
            if frame.schema != schema:
                raise _SchemaDrift
            return frame

        def source(
            _columns: list[str] | None,
            _predicate: pl.Expr | None,
            _n_rows: int | None,
            _batch_size: int | None,
        ) -> Iterator[pl.DataFrame]:
            try:
                while held:
                    yield conform(held.pop(0))
                for frame in frames:
                    yield conform(frame)
            except BaseException as exc:
                failure.append(exc)
                raise

        try:
            register_io_source(source, schema=schema).sink_parquet(
                out, compression="lz4", statistics=True
            )
        except Exception as exc:
            out.unlink(missing_ok=True)
            if not failure:
                raise
            if isinstance(failure[0], _SchemaDrift):
                return DRIFT
            raise failure[0] from exc
        if unseen:
            _restore_null_columns(out, sorted(unseen))
        return STREAMED
    finally:
        close = getattr(frames, "close", None)
        if close is not None:
            close()


def _restore_null_columns(out: Path, columns: list[str]) -> None:
    """Devolve ``Null`` às ``columns`` de ``out`` (sem valor em nenhum pedaço)."""
    import polars as pl

    again = out.with_name(out.name + ".null")
    try:
        pl.scan_parquet(out).with_columns(
            [pl.col(c).cast(pl.Null) for c in columns]
        ).sink_parquet(again, compression="lz4", statistics=True)
        again.replace(out)
    finally:
        again.unlink(missing_ok=True)


def stream_member_parquet(path: Path, dataset_id: str, out: Path) -> bool:
    """``True`` se o membro foi gravado em fluxo (ver :func:`stream_member`)."""
    return stream_member(path, dataset_id, out) == STREAMED


class NeedsMemory(Exception):  # noqa: N818
    """O membro só se decodifica no caminho em memória (tipos que divergem)."""


def write_member(
    path: Path, dataset_id: str, out: Path, *, memory: bool | None = None
) -> None:
    """O membro decodificado como Parquet temporário, em fluxo se possível.

    Os pedaços de tipos concretos diferentes só se juntam no caminho em memória
    (``decode_frame``). ``memory`` escolhe o caminho: ``None`` (padrão) tenta o fluxo e
    cai na memória se precisar; ``False`` só tenta o fluxo e levanta
    :class:`NeedsMemory` se precisar da memória, para o agendador do pool cobrar o pico
    dele antes de refazer; ``True`` vai direto à memória (o pool já sabe que o fluxo
    não serve, e não lê o membro mais uma vez para descobrir).
    """
    if memory is not True:
        state = stream_member(path, dataset_id, out)
        if state == STREAMED:
            return
        if state == DRIFT and memory is False:
            raise NeedsMemory
    write_member_parquet(decode_frame(path, dataset_id), out)


class _Collector(logging.Handler):
    """Guarda os avisos do leitor no processo-filho para o principal repetir."""

    def __init__(self) -> None:
        super().__init__(level=logging.WARNING)
        self.records: list[LogRecord] = []

    def emit(self, record: logging.LogRecord) -> None:
        self.records.append((record.levelno, record.name, record.getMessage()))


def decode_to_parquet(
    path: str, dataset_id: str, out: str, memory: bool | None = None
) -> tuple[str | None, list[LogRecord]]:
    """Corpo de um processo-filho: decodifica ``path`` e grava ``out``.

    Devolve ``(None, avisos)`` ou ``(mensagem do erro, avisos)``; o erro vai como
    texto porque só a mensagem chega ao relatório. Em erro o temporário parcial é
    removido. Com ``memory`` falso um membro que só se decodifica em memória
    (:class:`NeedsMemory`) devolve ``(NEEDS_MEMORY, [])``: o pool refaz o pedido
    cobrando o pico desse caminho, e os avisos da tentativa se perdem para não se
    repetirem na segunda.
    """
    collector = _Collector()
    package = logging.getLogger("datasus_fetcher")
    package.addHandler(collector)
    try:
        write_member(Path(path), dataset_id, Path(out), memory=memory)
    except NeedsMemory:
        Path(out).unlink(missing_ok=True)
        return NEEDS_MEMORY, []
    except Exception as exc:
        Path(out).unlink(missing_ok=True)
        return str(exc).strip() or repr(exc), collector.records
    finally:
        package.removeHandler(collector)
    return None, collector.records


def decode_to_parquet_typed(
    path: str,
    dataset_id: str,
    out: str,
    memory: bool | None = None,
    partition_keys: Sequence[str] = (),
) -> tuple[str | None, list[LogRecord], dict[str, Any]]:
    """Decodifica ``path`` em ``out`` e aplica o contrato tipado, se houver.

    Mantém :func:`decode_to_parquet` com a assinatura de dois valores para testes
    e chamadores que esperam apenas o Parquet decodificado.
    """
    error, records = decode_to_parquet(path, dataset_id, out, memory=memory)
    if error is not None:
        return error, records, {}
    from datasus_fetcher.lake_contratos import (
        conform_staged_parquet,
        contrato,
        contrato_do_arquivo,
    )

    contract = contrato(dataset_id)
    if contract is None:
        return None, records, {}
    contract = contrato_do_arquivo(dataset_id, path)
    try:
        cast_nulls, cast_report, missing_columns = conform_staged_parquet(
            Path(out), contract, partition_keys=partition_keys
        )
    except Exception as exc:
        Path(out).unlink(missing_ok=True)
        return str(exc).strip() or repr(exc), records, {}
    meta: dict[str, Any] = {}
    if cast_nulls:
        meta["cast_nulls"] = cast_nulls
    if cast_report:
        meta["cast_report"] = cast_report
    if missing_columns:
        meta["missing_columns"] = missing_columns
    return None, records, meta


def worker_main() -> None:
    """Laço de um processo-filho: uma linha JSON de tarefa, uma de resposta.

    O ``stdout`` verdadeiro fica reservado às respostas; o que a biblioteca imprimir
    por engano vai para o ``stderr``. Sai quando o ``stdin`` fecha.
    """
    reply = os.fdopen(os.dup(1), "w", encoding="utf-8")
    os.dup2(2, 1)
    for line in sys.stdin:
        task = json.loads(line)
        if task.get("apply_contract"):
            error, records, meta = decode_to_parquet_typed(
                task["path"],
                task["dataset"],
                task["out"],
                task.get("memory"),
                task.get("partition_keys", ()),
            )
            payload: dict[str, Any] = {
                "error": error,
                "records": records,
                "meta": meta,
            }
        else:
            error, records = decode_to_parquet(
                task["path"], task["dataset"], task["out"], task.get("memory")
            )
            payload = {"error": error, "records": records}
        reply.write(json.dumps(payload) + "\n")
        reply.flush()


_WORKER_CODE = (
    "import json, sys; sys.path[:] = json.loads(sys.argv[1]); "
    "from datasus_fetcher._decode_pool import worker_main; worker_main()"
)


class WorkerDied(RuntimeError):
    """O processo-filho acabou sem responder (morto pelo sistema, por exemplo)."""


class Runner(Protocol):
    """O que :func:`run_jobs` pede aos processos: decodificar um membro."""

    def run(
        self,
        path: Path,
        dataset_id: str,
        out: Path,
        recycle: bool = False,
        memory: bool = False,
    ) -> tuple[str | None, list]:
        """Decodifica ``path`` em ``out``; ``(erro ou None, avisos)``.

        Com ``recycle`` o processo que decodificou sai antes de a chamada voltar
        (a memória que ele reteve volta ao sistema) e outro toma o lugar dele.
        Sem ``memory`` o membro que só se decodifica em memória levanta
        :class:`NeedsMemory` (o pool o refaz com ``memory=True``, cobrando o pico).
        """
        ...

    def close(self) -> None:
        """Encerra os processos (esperando-os sair)."""
        ...

    def terminate(self) -> None:
        """Encerra os processos já, sem esperar o que fazem."""
        ...


def worker_env() -> dict[str, str]:
    """Ambiente dos filhos: o do pai (``TMPDIR`` inclusive) e 2 threads por pool.

    O Polars abre uma thread por núcleo em cada processo, e o ``fastdbf`` (rayon)
    também; com vários filhos isso sobre-assina a CPU, e dois bastam (o trabalho que
    escala é o dos próprios filhos). Medido numa máquina ociosa, em um membro de
    840 MB de ``.dbf``: o rayon com todos os núcleos (8) gasta 40 s de CPU para 20 s
    de relógio; com 1 thread, 28 s de CPU para 25 s de relógio. Quem definir
    ``POLARS_MAX_THREADS`` ou ``RAYON_NUM_THREADS`` manda.
    """
    env = dict(os.environ)
    env.setdefault("POLARS_MAX_THREADS", "2")
    env.setdefault("RAYON_NUM_THREADS", "2")
    return env


class _Worker:
    def __init__(self) -> None:
        self.dead = False
        self.process = subprocess.Popen(
            [sys.executable, "-c", _WORKER_CODE, json.dumps(sys.path)],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            env=worker_env(),
        )

    @property
    def stdin(self) -> IO[str]:
        assert self.process.stdin is not None
        return self.process.stdin

    @property
    def stdout(self) -> IO[str]:
        assert self.process.stdout is not None
        return self.process.stdout

    def stop(self, *, kill: bool = False) -> None:
        """Encerra o processo e espera ele sair (o ``stdin`` fechado acaba o laço)."""
        self.dead = True
        if kill:
            self.process.kill()
        try:
            self.stdin.close()
        except OSError:
            pass
        try:
            self.process.wait(timeout=30)
        except subprocess.TimeoutExpired:
            self.process.kill()
            self.process.wait()
        self.stdout.close()


class SubprocessRunner:
    supports_contract = True
    """``workers`` processos Python que decodificam um membro de cada vez.

    Um processo guarda a memória que o alocador não devolveu (medido: 38% do pico
    de um membro grande, ocioso depois dele) e ela não volta ao sistema; por isso
    quem decodificou um membro grande (``recycle``) sai e outro nasce no lugar. O
    pedido só termina depois de o processo antigo sair.
    """

    def __init__(self, workers: int) -> None:
        self._free: queue.Queue[_Worker] = queue.Queue()
        self._all: list[_Worker] = []
        self._lock = threading.Lock()
        self.spawned = 0
        for _ in range(workers):
            self._free.put(self._spawn())

    def _spawn(self) -> _Worker:
        worker = _Worker()
        with self._lock:
            self._all.append(worker)
            self.spawned += 1
        return worker

    def run(
        self,
        path: Path,
        dataset_id: str,
        out: Path,
        recycle: bool = False,
        memory: bool = False,
        *,
        apply_contract: bool = False,
        partition_keys: Sequence[str] = (),
    ) -> tuple[str | None, list] | tuple[str | None, list, dict[str, Any]]:
        worker = self._free.get()
        try:
            if worker.dead:
                raise WorkerDied("processo de decodificação já havia morrido")
            task: dict[str, Any] = {
                "path": str(path),
                "dataset": dataset_id,
                "out": str(out),
                "memory": memory,
            }
            if apply_contract:
                task["apply_contract"] = True
                task["partition_keys"] = list(partition_keys)
            message = json.dumps(task)
            try:
                worker.stdin.write(message + "\n")
                worker.stdin.flush()
                line = worker.stdout.readline()
                if not line:
                    raise WorkerDied(
                        f"saiu sem responder (código {worker.process.poll()})"
                    )
                reply: dict[str, Any] = json.loads(line)
                error = reply["error"]
                records = [(int(r[0]), str(r[1]), str(r[2])) for r in reply["records"]]
                meta = reply.get("meta") if apply_contract else None
            except WorkerDied:
                worker.stop(kill=True)
                raise
            except (OSError, ValueError, KeyError, TypeError, IndexError) as exc:
                # Pipe quebrado, linha que não é JSON (algo escreveu no stdout) ou
                # resposta fora do formato: o processo não é mais confiável.
                worker.stop(kill=True)
                raise WorkerDied(f"resposta inválida do processo ({exc!r})") from exc
            if recycle:
                worker.stop()
                try:
                    worker = self._spawn()
                except Exception:
                    # Sem processo novo (fork sem memória, por exemplo): o membro
                    # já decodificado vale; o slot fica com o processo parado e o
                    # próximo pedido vira WorkerDied, que cai no caminho serial.
                    pass
            if error == NEEDS_MEMORY:
                raise NeedsMemory
            if apply_contract:
                return error, records, meta if isinstance(meta, dict) else {}
            return error, records
        finally:
            self._free.put(worker)

    def close(self) -> None:
        for worker in self._all:
            try:
                worker.stdin.close()
            except OSError:
                pass
        for worker in self._all:
            worker.stop()

    def terminate(self) -> None:
        for worker in self._all:
            worker.process.kill()
        self.close()


@dataclass(frozen=True)
class Job:
    """Um membro a decodificar e o Parquet temporário que o receberá."""

    path: Path
    out: Path
    dbf_bytes: int
    piece_cells: int = 0
    member_cells: int = 0
    #: O membro só se decodifica em memória (tipos de pedaços que divergem): o
    #: custo passa a ser o do DataFrame inteiro, não o de um pedaço.
    in_memory: bool = False

    @property
    def cost(self) -> int:
        """Pico de memória estimado deste membro."""
        if self.in_memory:
            return estimate_peak_bytes(
                self.dbf_bytes, self.piece_cells, self.member_cells
            )
        return estimate_peak_bytes(self.dbf_bytes, self.piece_cells)

    def in_memory_job(self) -> Job:
        """O mesmo membro, para o caminho em memória (custo do quadro inteiro)."""
        return replace(self, in_memory=True)


@dataclass
class Outcome:
    """Resultado de um membro: ``error`` (se falhou) e ``retry`` (refazer em série).

    ``memory``: o processo parou ao ver que o membro só se decodifica em memória; o
    agendador o devolve à fila com o custo do caminho em memória.
    """

    error: str | None = None
    retry: bool = False
    memory: bool = False
    cast_nulls: dict[str, int] = field(default_factory=dict)
    cast_report: dict[str, Any] = field(default_factory=dict)
    missing_columns: list[str] = field(default_factory=list)


def effective_budget(jobs: Sequence[Job], budget: int | None = None) -> int:
    """Teto de memória efetivo: o pedido, ou o do maior membro mais a folga."""
    if budget is not None:
        return budget
    return max((j.cost for j in jobs), default=0) + HEADROOM_BYTES


def should_parallelize(jobs: Sequence[Job], workers: int) -> bool:
    """Se vale subir processos: ≥ 2 membros, ≥ 2 concorrentes e trabalho suficiente."""
    if workers < 2 or len(jobs) < 2:
        return False
    return sum(j.dbf_bytes for j in jobs) >= MIN_PARALLEL_BYTES


def run_jobs(
    jobs: Sequence[Job],
    dataset_id: str,
    *,
    workers: int,
    budget: int | None = None,
    runner: Runner | None = None,
    headroom: Callable[[], int | None] | None = None,
    margin: int | None = None,
    apply_contract: bool = False,
    partition_keys: Sequence[str] = (),
) -> dict[Path, Outcome]:
    """Decodifica ``jobs`` em processos, respeitando ``workers`` e o teto de memória.

    Os membros entram do maior para o menor (o último a terminar costuma ser o maior)
    e um membro só começa se a soma das estimativas em andamento mais a dele couber
    em ``budget``; com nada em andamento ele começa de qualquer modo. Os processos
    existem só durante esta chamada: acabada a decodificação, eles saem e a memória
    deles volta antes de o escritor usar a sua.

    Além do teto local, um membro que se junta a outro em andamento só entra se a
    folga de memória lida em ``headroom`` (por padrão a do cgroup e da máquina,
    onde os outros datasets também gastam) cobrir o pico dele, ``margin`` e metade
    do que os em andamento ainda vão crescer; se não cobrir, espera e lê de novo.
    O primeiro membro entra sempre (com a folga baixa a decodificação cai para um
    processo, como a serial). ``margin`` ``None`` desliga a verificação.

    Returns:
        Um :class:`Outcome` por membro. ``retry`` marca o membro que os processos
        não chegaram a decodificar (um deles morreu, por exemplo); o chamador o
        decodifica no próprio processo, como antes.
    """
    ceiling = effective_budget(jobs, budget)
    probe = headroom if headroom is not None else memory_headroom
    floor = configured_margin() if margin is None else margin
    pending = sorted(jobs, key=lambda j: j.cost, reverse=True)
    results: dict[Path, Outcome] = {}
    inflight: dict[Future, Job] = {}
    used = 0
    procs = runner if runner is not None else SubprocessRunner(workers)
    threads = ThreadPoolExecutor(max_workers=workers, thread_name_prefix="decode")
    broken = False
    waiting: dict[Path, float] = {}
    try:
        while pending or inflight:
            if broken:
                # Um processo morreu: o que ainda não começou vai para o caminho serial.
                for job in pending:
                    results[job.path] = Outcome(retry=True)
                pending.clear()
            admitted = not broken
            gated = False
            while admitted and pending and len(inflight) < workers:
                admitted = False
                for index, job in enumerate(pending):
                    if inflight and used + job.cost > ceiling:
                        continue
                    if inflight and floor is not None:
                        room = probe()
                        if room is not None and room < (
                            job.cost + floor + int(IN_FLIGHT_SHARE * used)
                        ):
                            gated = True
                            continue
                    if (
                        not inflight
                        and job.in_memory
                        and floor is not None
                        and _waits_for_room(job, ceiling, probe, waiting)
                    ):
                        gated = True
                        continue
                    pending.pop(index)
                    extra: dict[str, Any] = {"memory": True} if job.in_memory else {}
                    if apply_contract and getattr(procs, "supports_contract", False):
                        extra["apply_contract"] = True
                        extra["partition_keys"] = partition_keys
                    future = threads.submit(
                        procs.run,
                        job.path,
                        dataset_id,
                        job.out,
                        job.cost > RECYCLE_BYTES,
                        **extra,
                    )
                    inflight[future] = job
                    used += job.cost
                    admitted = True
                    break
            if not inflight:
                if gated:
                    time.sleep(GATE_POLL_SECONDS)
                continue
            done, _ = wait(
                inflight,
                timeout=GATE_POLL_SECONDS if gated else None,
                return_when=FIRST_COMPLETED,
            )
            for future in done:
                job = inflight.pop(future)
                used -= job.cost
                outcome = _outcome(future, job)
                if outcome.memory and not broken:
                    # Os tipos dos pedaços divergem: só o caminho em memória junta o
                    # membro. Volta à fila com o custo dele, que costuma passar do
                    # teto (e então ele roda sozinho, depois dos que já andam).
                    logger.info(
                        "decode: %s tem pedaços de tipos diferentes; refazendo em "
                        "memória (pico estimado %d MB)",
                        job.path.name,
                        job.in_memory_job().cost // MB,
                    )
                    pending.insert(0, job.in_memory_job())
                    continue
                if outcome.memory:
                    outcome = Outcome(retry=True)
                results[job.path] = outcome
                broken = broken or outcome.retry
    except BaseException:
        procs.terminate()
        raise
    else:
        procs.close()
    finally:
        threads.shutdown(wait=True, cancel_futures=True)
    return results


def _waits_for_room(
    job: Job,
    ceiling: int,
    probe: Callable[[], int | None],
    waiting: dict[Path, float],
) -> bool:
    """Se o membro de caminho em memória, sozinho, deve esperar a folga de memória.

    Ele entra com o pool vazio e não passa pelo teto local, mas o pico dele (o
    membro inteiro, de 4 a 28 GB) pode passar do que a máquina tem livre agora: espera
    a folga (cgroup e ``MemAvailable``, como a dos outros) cobrir o menor entre o custo
    e o teto, até ``IN_MEMORY_WAIT_SECONDS``; passado o prazo roda assim mesmo, com
    aviso, pois o caminho serial teria o mesmo pico.
    """
    room = probe()
    need = min(job.cost, ceiling)
    if room is None or room >= need:
        waiting.pop(job.path, None)
        return False
    started = waiting.setdefault(job.path, time.monotonic())
    if time.monotonic() - started >= IN_MEMORY_WAIT_SECONDS:
        logger.warning(
            "decode: %s espera há %d min por folga de memória (%d MB livres, pico "
            "estimado %d MB); decodificando assim mesmo",
            job.path.name,
            IN_MEMORY_WAIT_SECONDS // 60,
            room // MB,
            job.cost // MB,
        )
        waiting.pop(job.path, None)
        return False
    return True


def _outcome(future: Future, job: Job) -> Outcome:
    try:
        raw = future.result()
        if len(raw) == 3:
            error, records, meta = raw
        else:
            error, records = raw
            meta = {}
    except NeedsMemory:
        job.out.unlink(missing_ok=True)
        return Outcome(memory=True)
    except WorkerDied as exc:
        logger.warning("decode: %s (%s); refazendo aqui", job.path.name, exc)
        job.out.unlink(missing_ok=True)
        return Outcome(retry=True)
    for level, name, message in records:
        logging.getLogger(name).log(level, "%s", message)
    if error is not None:
        job.out.unlink(missing_ok=True)
        return Outcome(error=error)
    return Outcome(
        cast_nulls=dict(meta.get("cast_nulls", {})),
        cast_report=dict(meta.get("cast_report", {})),
        missing_columns=list(meta.get("missing_columns", ())),
    )
