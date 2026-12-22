"""Tests for the parallel decoding of a period's members (``_decode_pool``)."""

from __future__ import annotations

import hashlib
import logging
import struct
import threading
import time
from pathlib import Path

import polars as pl
import pytest

pytest.importorskip("quantilica.analytics.lake")
pytest.importorskip("duckdb")

import datasus_fetcher.lake as lake_module  # noqa: E402
from datasus_fetcher import _decode_pool, reader  # noqa: E402
from datasus_fetcher._decode_pool import Job, Outcome, WorkerDied  # noqa: E402
from datasus_fetcher.lake import SOURCE_ID, converter  # noqa: E402

FIXTURE_DBC = Path(__file__).parent / "fixtures" / "DOAC1996.dbc"
MB = 2**20


@pytest.fixture(autouse=True)
def _no_memory_gate(monkeypatch: pytest.MonkeyPatch) -> None:
    """The tests of the scheduler must not depend on this machine's free memory."""
    monkeypatch.setenv(_decode_pool.MARGIN_ENV, "-1")


def _period(raw: Path, ufs: tuple[str, ...]) -> None:
    raw.mkdir(exist_ok=True)
    for uf in ufs:
        (raw / f"DO{uf}1996.dbc").write_bytes(FIXTURE_DBC.read_bytes())


# --- configuration ---------------------------------------------------------------


def test_default_workers_is_half_the_cores_up_to_four(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv(_decode_pool.WORKERS_ENV, raising=False)
    for cores, expected in ((1, 1), (2, 1), (4, 2), (8, 4), (32, 4)):
        monkeypatch.setattr(_decode_pool.os, "cpu_count", lambda c=cores: c)
        assert _decode_pool.configured_workers() == expected
    monkeypatch.setattr(_decode_pool.os, "cpu_count", lambda: None)
    assert _decode_pool.configured_workers() == 1


@pytest.mark.parametrize(
    ("raw", "expected"), [("1", 1), ("3", 3), ("0", 1), ("-2", 1), (" 6 ", 6)]
)
def test_workers_env(monkeypatch: pytest.MonkeyPatch, raw: str, expected: int) -> None:
    monkeypatch.setenv(_decode_pool.WORKERS_ENV, raw)
    assert _decode_pool.configured_workers() == expected


def test_invalid_workers_env_falls_back_with_a_warning(
    monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    monkeypatch.setenv(_decode_pool.WORKERS_ENV, "muitos")
    monkeypatch.setattr(_decode_pool.os, "cpu_count", lambda: 8)
    with caplog.at_level(logging.WARNING):
        assert _decode_pool.configured_workers() == 4
    assert "DATASUS_DECODE_WORKERS" in caplog.text


def test_memory_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv(_decode_pool.MEMORY_ENV, raising=False)
    assert _decode_pool.configured_budget() is None
    monkeypatch.setenv(_decode_pool.MEMORY_ENV, "2048")
    assert _decode_pool.configured_budget() == 2048 * MB
    monkeypatch.setenv(_decode_pool.MEMORY_ENV, "0")
    assert _decode_pool.configured_budget() is None
    monkeypatch.setenv(_decode_pool.MEMORY_ENV, "x")
    assert _decode_pool.configured_budget() is None


# --- estimate --------------------------------------------------------------------


def test_estimate_of_a_dbc_is_the_size_of_its_dbf(tmp_path: Path) -> None:
    dbf = reader.decompress_dbc(FIXTURE_DBC, tmp_path / "x.dbf")
    assert _decode_pool.estimate_dbf_bytes(FIXTURE_DBC) == dbf.stat().st_size
    assert _decode_pool.estimate_dbf_bytes(dbf) == dbf.stat().st_size


def test_estimate_of_a_corrupt_header_is_bounded(tmp_path: Path) -> None:
    junk = tmp_path / "x.dbc"
    junk.write_bytes(b"isto nao e um dbc")
    assert _decode_pool.estimate_dbf_bytes(junk) == junk.stat().st_size * 12
    huge = bytearray(32)
    huge[4:8] = struct.pack("<I", 4_000_000_000)
    huge[8:12] = struct.pack("<HH", 65, 60_000)
    junk.write_bytes(bytes(huge))
    assert _decode_pool.estimate_dbf_bytes(junk) == junk.stat().st_size * 12
    junk.write_bytes(b"ab")  # shorter than the header fields
    assert _decode_pool.estimate_dbf_bytes(junk) == 2 * 12


def test_peak_estimate_grows_with_the_dbf() -> None:
    small = _decode_pool.estimate_peak_bytes(10 * MB)
    big = _decode_pool.estimate_peak_bytes(1900 * MB)
    assert small < big
    # measured: 1.9 GB of .dbf peaks at 7.9 GB; the estimate must not be lower
    assert big >= 7900 * MB


def test_peak_estimate_by_cells_does_not_grow_with_the_dbf() -> None:
    # streamed: only the piece read at once counts (sia-pa measured at 1.2 GB for
    # 1.9 GB of .dbf, sinan-deng at 2.3 GB for 2.0 GB of .dbf)
    cells = 5_100_000
    assert _decode_pool.estimate_peak_bytes(10 * MB, cells) == (
        _decode_pool.estimate_peak_bytes(1900 * MB, cells)
    )
    assert _decode_pool.estimate_peak_bytes(0, 12_500_000) >= 2300 * MB
    assert _decode_pool.estimate_peak_bytes(0, 5_100_000) >= 1220 * MB


def test_piece_cells_follow_records_times_fields(tmp_path: Path) -> None:
    def dbf(records: int, fields: int, record_len: int) -> Path:
        path = tmp_path / f"{records}-{fields}.dbf"
        header_len = 32 + 32 * fields + 1
        head = struct.pack("<BBBBIHH", 3, 24, 1, 1, records, header_len, record_len)
        path.write_bytes(head + b"\0" * 20)
        return path

    # small: the whole file is read at once
    assert _decode_pool.estimate_piece_cells(dbf(1000, 10, 100)) == 1000 * 10
    # large: the piece is DBF_CHUNK_BYTES of records
    rows = reader.DBF_CHUNK_BYTES // 400
    assert _decode_pool.estimate_piece_cells(dbf(10_000_000, 60, 400)) == rows * 60
    assert _decode_pool.estimate_piece_cells(tmp_path / "sem-cabecalho") == 0


# --- scheduler (fake processes) ----------------------------------------------------


class _FakeRunner:
    """Stands for the worker processes: records what ran and how many at once."""

    def __init__(
        self,
        costs: dict[Path, int],
        *,
        errors: dict[str, str] | None = None,
        dies: set[str] | None = None,
        delay: float = 0.03,
    ) -> None:
        self.costs = costs
        self.errors = errors or {}
        self.dies = dies or set()
        self.delay = delay
        self.lock = threading.Lock()
        self.running: dict[Path, int] = {}
        self.order: list[str] = []
        self.recycled: dict[str, bool] = {}
        self.together: list[frozenset[Path]] = []
        self.max_running = 0
        self.max_cost = 0
        self.closed = False
        self.terminated = False

    def run(
        self,
        path: Path,
        dataset_id: str,
        out: Path,
        recycle: bool = False,
        memory: bool = False,
    ):
        with self.lock:
            self.recycled[path.name] = recycle
            self.order.append(path.name)
            self.running[path] = self.costs[path]
            self.together.append(frozenset(self.running))
            self.max_running = max(self.max_running, len(self.running))
            self.max_cost = max(self.max_cost, sum(self.running.values()))
        time.sleep(self.delay)
        with self.lock:
            del self.running[path]
        if path.name in self.dies:
            raise WorkerDied("morto")
        if path.name in self.errors:
            return self.errors[path.name], []
        out.write_bytes(b"x")
        return None, [(logging.WARNING, "datasus_fetcher.reader", f"aviso {path.name}")]

    def close(self) -> None:
        self.closed = True

    def terminate(self) -> None:
        self.terminated = True


def _jobs(tmp_path: Path, sizes_mb: list[int]) -> list[Job]:
    return [
        Job(tmp_path / f"m{i}.dbc", tmp_path / f"m{i}.parquet", size * MB)
        for i, size in enumerate(sizes_mb)
    ]


def _costs(jobs: list[Job]) -> dict[Path, int]:
    return {j.path: j.cost for j in jobs}


def test_concurrency_never_exceeds_workers(tmp_path: Path) -> None:
    jobs = _jobs(tmp_path, [10] * 12)
    fake = _FakeRunner(_costs(jobs))
    out = _decode_pool.run_jobs(jobs, "sia-pa", workers=3, budget=10**12, runner=fake)
    assert fake.max_running == 3
    assert all(o == Outcome() for o in out.values()) and len(out) == 12
    assert fake.closed and not fake.terminated


def test_memory_ceiling_limits_what_runs_together(tmp_path: Path) -> None:
    jobs = _jobs(tmp_path, [100] * 8)
    cost = jobs[0].cost
    fake = _FakeRunner(_costs(jobs))
    _decode_pool.run_jobs(jobs, "sia-pa", workers=4, budget=2 * cost + 1, runner=fake)
    assert fake.max_running == 2
    assert fake.max_cost <= 2 * cost + 1


def test_a_member_over_the_ceiling_runs_alone(tmp_path: Path) -> None:
    jobs = _jobs(tmp_path, [2000, 10, 10, 10])
    big = jobs[0]
    fake = _FakeRunner(_costs(jobs), delay=0.08)
    ceiling = jobs[1].cost * 2 + 1  # far below the big member's own estimate
    assert big.cost > ceiling
    result = _decode_pool.run_jobs(
        jobs, "sia-pa", workers=4, budget=ceiling, runner=fake
    )
    assert all(o == Outcome() for o in result.values())
    assert fake.order[0] == big.path.name  # largest first
    # while the big one ran, nobody else was admitted
    with_big = [group for group in fake.together if big.path in group]
    assert with_big and all(len(group) == 1 for group in with_big)
    # the small ones then ran two at a time (the ceiling)
    assert fake.max_running == 2


def test_automatic_ceiling_is_the_largest_member_plus_headroom(
    tmp_path: Path,
) -> None:
    jobs = _jobs(tmp_path, [500, 100, 100, 100])
    assert (
        _decode_pool.effective_budget(jobs)
        == jobs[0].cost + _decode_pool.HEADROOM_BYTES
    )
    assert _decode_pool.effective_budget(jobs, 123) == 123
    assert _decode_pool.effective_budget([]) == _decode_pool.HEADROOM_BYTES
    fake = _FakeRunner(_costs(jobs))
    _decode_pool.run_jobs(jobs, "sia-pa", workers=4, runner=fake)
    # the process tree never goes past "largest member + headroom" of estimates
    assert fake.max_cost <= jobs[0].cost + _decode_pool.HEADROOM_BYTES


def test_largest_members_start_first(tmp_path: Path) -> None:
    jobs = _jobs(tmp_path, [5, 50, 20, 80, 1])
    fake = _FakeRunner(_costs(jobs))
    _decode_pool.run_jobs(jobs, "sia-pa", workers=1, budget=10**12, runner=fake)
    assert fake.order == ["m3.dbc", "m1.dbc", "m2.dbc", "m0.dbc", "m4.dbc"]


def test_failure_of_a_member_is_isolated(tmp_path: Path) -> None:
    jobs = _jobs(tmp_path, [10, 10, 10])
    jobs[1].out.write_bytes(b"parcial")
    fake = _FakeRunner(_costs(jobs), errors={"m1.dbc": "not a dbc"})
    out = _decode_pool.run_jobs(jobs, "sia-pa", workers=3, budget=10**12, runner=fake)
    assert out[jobs[1].path] == Outcome(error="not a dbc")
    assert out[jobs[0].path] == Outcome() and out[jobs[2].path] == Outcome()
    assert not jobs[1].out.exists()  # the partial temporary goes away


def test_a_dead_worker_sends_the_rest_to_the_serial_path(tmp_path: Path) -> None:
    jobs = _jobs(tmp_path, [80, 10, 10, 10, 10])
    fake = _FakeRunner(_costs(jobs), dies={"m0.dbc"})
    out = _decode_pool.run_jobs(jobs, "sia-pa", workers=1, budget=10**12, runner=fake)
    assert out[jobs[0].path].retry
    # workers=1: the others had not started when the first one died
    assert all(out[j.path].retry for j in jobs)
    assert fake.order == ["m0.dbc"]


def test_worker_warnings_are_logged_by_the_parent(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    jobs = _jobs(tmp_path, [10, 10])
    fake = _FakeRunner(_costs(jobs))
    with caplog.at_level(logging.WARNING, logger="datasus_fetcher"):
        _decode_pool.run_jobs(jobs, "sia-pa", workers=2, budget=10**12, runner=fake)
    assert "aviso m0.dbc" in caplog.text and "aviso m1.dbc" in caplog.text


def test_interrupt_terminates_the_processes(tmp_path: Path) -> None:
    jobs = _jobs(tmp_path, [10, 10])
    fake = _FakeRunner(_costs(jobs))

    def boom(path: Path, dataset_id: str, out: Path, recycle: bool = False):
        raise KeyboardInterrupt

    fake.run = boom  # type: ignore[method-assign]
    with pytest.raises(KeyboardInterrupt):
        _decode_pool.run_jobs(jobs, "sia-pa", workers=2, budget=10**12, runner=fake)
    assert fake.terminated


def test_should_parallelize() -> None:
    small = [Job(Path("a"), Path("a.p"), 1 * MB), Job(Path("b"), Path("b.p"), 1 * MB)]
    big = [Job(Path("a"), Path("a.p"), 50 * MB), Job(Path("b"), Path("b.p"), 50 * MB)]
    assert not _decode_pool.should_parallelize(small, 4)
    assert not _decode_pool.should_parallelize(big, 1)
    assert not _decode_pool.should_parallelize(big[:1], 4)
    assert _decode_pool.should_parallelize(big, 2)


# --- the worker process ------------------------------------------------------------


def test_worker_function_writes_the_same_parquet_as_the_serial_path(
    tmp_path: Path,
) -> None:
    serial = tmp_path / "serial.parquet"
    _decode_pool.write_member_parquet(
        lake_module._decode(FIXTURE_DBC, "sim-do-cid10"), serial
    )
    out = tmp_path / "worker.parquet"
    error, records = _decode_pool.decode_to_parquet(
        str(FIXTURE_DBC), "sim-do-cid10", str(out)
    )
    assert error is None and records == []
    assert out.read_bytes() == serial.read_bytes()


def test_worker_function_reports_errors_and_removes_the_partial_file(
    tmp_path: Path,
) -> None:
    junk = tmp_path / "DOSP1996.dbc"
    junk.write_bytes(b"isto nao e um dbc")
    out = tmp_path / "x.parquet"
    out.write_bytes(b"parcial")
    error, _ = _decode_pool.decode_to_parquet(str(junk), "sim-do-cid10", str(out))
    assert error
    assert not out.exists()


def test_worker_function_carries_the_readers_warnings(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def noisy(path: Path, dataset_id: str):
        logging.getLogger("datasus_fetcher.reader").warning("fastdbf divergiu")
        logging.getLogger("datasus_fetcher.reader").debug("ruído")
        yield pl.DataFrame({"a": [1]})

    monkeypatch.setattr(_decode_pool, "_member_frames", noisy)
    error, records = _decode_pool.decode_to_parquet(
        "x.dbc", "sia-pa", str(tmp_path / "o.parquet")
    )
    assert error is None
    assert records == [(logging.WARNING, "datasus_fetcher.reader", "fastdbf divergiu")]
    # the collector leaves the logger as it found it
    assert not any(
        isinstance(h, _decode_pool._Collector)
        for h in logging.getLogger("datasus_fetcher").handlers
    )


def test_real_worker_processes_round_trip(tmp_path: Path) -> None:
    junk = tmp_path / "DOSP1996.dbc"
    junk.write_bytes(b"isto nao e um dbc")
    runner = _decode_pool.SubprocessRunner(2)
    try:
        ok = tmp_path / "ok.parquet"
        error, records = runner.run(FIXTURE_DBC, "sim-do-cid10", ok)
        assert error is None and records == []
        expected = tmp_path / "expected.parquet"
        _decode_pool.write_member_parquet(
            lake_module._decode(FIXTURE_DBC, "sim-do-cid10"), expected
        )
        assert ok.read_bytes() == expected.read_bytes()
        bad = tmp_path / "bad.parquet"
        error, _ = runner.run(junk, "sim-do-cid10", bad)
        assert error and not bad.exists()
    finally:
        runner.close()
    assert all(w.process.poll() is not None for w in runner._all)


def test_a_killed_worker_is_reported_as_dead(tmp_path: Path) -> None:
    runner = _decode_pool.SubprocessRunner(1)
    try:
        runner._all[0].process.kill()
        runner._all[0].process.wait()
        with pytest.raises(WorkerDied):
            runner.run(FIXTURE_DBC, "sim-do-cid10", tmp_path / "o.parquet")
        with pytest.raises(WorkerDied):  # and stays dead for the next member
            runner.run(FIXTURE_DBC, "sim-do-cid10", tmp_path / "o.parquet")
    finally:
        runner.close()


# --- the converter, serial x parallel ------------------------------------------------


def _hash_members(monkeypatch: pytest.MonkeyPatch) -> dict[str, str]:
    """Hashes (by ``_origem`` key) of the temporary Parquets the writer receives."""
    seen: dict[str, str] = {}
    stage = lake_module.LakeWriter._stage_member

    def staging(self, conn, data, src, key, *args, **kwargs):
        seen[key] = hashlib.sha256(Path(data).read_bytes()).hexdigest()
        return stage(self, conn, data, src, key, *args, **kwargs)

    monkeypatch.setattr(lake_module.LakeWriter, "_stage_member", staging)
    return seen


def _convert(raw: Path, lake: Path) -> lake_module.ConvertResult:
    return converter.convert(raw, lake)


def _read_group(lake: Path) -> pl.DataFrame:
    path = next((lake / SOURCE_ID).rglob("*.parquet"))
    return pl.read_parquet(path)


@pytest.fixture
def force_pool(monkeypatch: pytest.MonkeyPatch) -> None:
    """Fixtures are tiny: lower the size under which the period is decoded serially."""
    monkeypatch.setattr(_decode_pool, "MIN_PARALLEL_BYTES", 0)


def test_parallel_period_is_the_same_as_serial(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, force_pool: None
) -> None:
    raw = tmp_path / "raw"
    _period(raw, ("AC", "RO", "SP", "MG", "RJ"))
    hashes = _hash_members(monkeypatch)

    monkeypatch.setenv(_decode_pool.WORKERS_ENV, "1")
    res_serial = _convert(raw, tmp_path / "serial")
    serial_hashes, hashes_after = dict(hashes), None
    hashes.clear()

    runners: list[_decode_pool.SubprocessRunner] = []
    original = _decode_pool.SubprocessRunner

    def spy(workers: int) -> _decode_pool.SubprocessRunner:
        runners.append(original(workers))
        return runners[-1]

    monkeypatch.setattr(_decode_pool, "SubprocessRunner", spy)
    monkeypatch.setenv(_decode_pool.WORKERS_ENV, "3")
    res_parallel = _convert(raw, tmp_path / "parallel")
    hashes_after = dict(hashes)

    assert len(runners) == 1  # the pool really ran, once, for the period
    assert not res_serial.errors and not res_parallel.errors
    assert (res_serial.converted, res_serial.skipped) == (5, 0)
    assert (res_parallel.converted, res_parallel.skipped) == (5, 0)
    # what the writer receives is byte for byte the same
    assert hashes_after == serial_hashes and len(serial_hashes) == 5
    a, b = _read_group(tmp_path / "serial"), _read_group(tmp_path / "parallel")
    assert a.schema == b.schema and a.height == b.height == 5 * 2263
    # same rows, in the order of the sort keys, per member in the same order
    key = ["sigla_uf_arquivo", "_origem"]
    assert a.select(key).equals(b.select(key))
    assert a.sort(a.columns).equals(b.sort(a.columns))
    assert list(runners[0]._all) and all(
        w.process.poll() is not None for w in runners[0]._all
    )


def test_one_worker_keeps_the_serial_behaviour(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, force_pool: None
) -> None:
    raw = tmp_path / "raw"
    _period(raw, ("AC", "RO", "SP"))
    monkeypatch.setenv(_decode_pool.WORKERS_ENV, "1")

    def forbidden(workers: int):
        raise AssertionError("no process may start with DATASUS_DECODE_WORKERS=1")

    monkeypatch.setattr(_decode_pool, "SubprocessRunner", forbidden)
    decoded: list[str] = []
    decode = lake_module._write_member

    def counting(path: Path, dataset_id: str, out: Path) -> None:
        decoded.append(path.name)
        decode(path, dataset_id, out)

    monkeypatch.setattr(lake_module, "_write_member", counting)
    res = _convert(raw, tmp_path / "lake")
    assert not res.errors, res.errors
    assert sorted(decoded) == ["DOAC1996.dbc", "DORO1996.dbc", "DOSP1996.dbc"]


def test_small_periods_do_not_start_processes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    raw = tmp_path / "raw"
    _period(raw, ("AC", "RO", "SP"))
    monkeypatch.setenv(_decode_pool.WORKERS_ENV, "4")

    def forbidden(workers: int):
        raise AssertionError("a period this small is decoded in the process")

    monkeypatch.setattr(_decode_pool, "SubprocessRunner", forbidden)
    res = _convert(raw, tmp_path / "lake")
    assert not res.errors and res.converted == 3


def test_a_bad_member_is_isolated_and_reported_like_the_serial_path(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, force_pool: None
) -> None:
    raw = tmp_path / "raw"
    _period(raw, ("AC", "RO", "MG"))
    (raw / "DOSP1996.dbc").write_bytes(b"isto nao e um dbc")
    (raw / "DOES1996.dbc").write_bytes(b"outro ruim")

    monkeypatch.setenv(_decode_pool.WORKERS_ENV, "1")
    serial = _convert(raw, tmp_path / "serial")
    monkeypatch.setenv(_decode_pool.WORKERS_ENV, "3")
    scratch = tmp_path / "scratch"
    monkeypatch.setenv("QUANTILICA_LAKE_SCRATCH", str(scratch))
    parallel = _convert(raw, tmp_path / "parallel")

    assert len(parallel.errors) == 2
    assert parallel.errors == serial.errors  # same messages, same order
    assert [e.split(":")[0] for e in parallel.errors] == [
        "DOES1996.dbc",
        "DOSP1996.dbc",
    ]
    assert (parallel.converted, parallel.skipped) == (3, 0)
    df = _read_group(tmp_path / "parallel")
    assert sorted(df["sigla_uf_arquivo"].unique().to_list()) == ["ac", "mg", "ro"]
    # nothing is left in the scratch: no member, no partial file
    assert list(scratch.glob("datasus-members-*")) == []
    assert list(scratch.rglob("*.parquet")) == []


def test_each_member_is_decoded_once_in_the_pool(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, force_pool: None
) -> None:
    raw = tmp_path / "raw"
    _period(raw, ("AC", "RO", "SP"))
    monkeypatch.setenv(_decode_pool.WORKERS_ENV, "3")
    calls: list[str] = []

    class Counting(_FakeRunner):
        def run(self, path: Path, dataset_id: str, out: Path, recycle=False):
            calls.append(path.name)
            error, records = _decode_pool.decode_to_parquet(
                str(path), dataset_id, str(out)
            )
            return error, records

    monkeypatch.setattr(_decode_pool, "SubprocessRunner", lambda n: Counting({}))
    res = _convert(raw, tmp_path / "lake")
    assert not res.errors, res.errors
    assert sorted(calls) == ["DOAC1996.dbc", "DORO1996.dbc", "DOSP1996.dbc"]
    assert res.converted == 3


def test_members_the_workers_could_not_decode_are_decoded_in_process(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, force_pool: None
) -> None:
    raw = tmp_path / "raw"
    _period(raw, ("AC", "RO", "SP"))
    monkeypatch.setenv(_decode_pool.WORKERS_ENV, "2")

    class Dying(_FakeRunner):
        def run(self, path: Path, dataset_id: str, out: Path, recycle=False):
            raise WorkerDied("OOM")

    monkeypatch.setattr(_decode_pool, "SubprocessRunner", lambda n: Dying({}))
    decoded: list[str] = []
    decode = lake_module._write_member

    def counting(path: Path, dataset_id: str, out: Path) -> None:
        decoded.append(path.name)
        decode(path, dataset_id, out)

    monkeypatch.setattr(lake_module, "_write_member", counting)
    res = _convert(raw, tmp_path / "lake")
    assert not res.errors, res.errors
    assert (res.converted, res.skipped) == (3, 0)
    assert sorted(decoded) == ["DOAC1996.dbc", "DORO1996.dbc", "DOSP1996.dbc"]
    assert _read_group(tmp_path / "lake").height == 3 * 2263


def test_second_run_skips_without_decoding_even_in_parallel(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, force_pool: None
) -> None:
    raw = tmp_path / "raw"
    _period(raw, ("AC", "RO", "SP"))
    monkeypatch.setenv(_decode_pool.WORKERS_ENV, "3")
    first = _convert(raw, tmp_path / "lake")
    assert (first.converted, first.skipped) == (3, 0)

    def forbidden(workers: int):
        raise AssertionError("everything is current: nothing to decode")

    monkeypatch.setattr(_decode_pool, "SubprocessRunner", forbidden)
    second = _convert(raw, tmp_path / "lake")
    assert (second.converted, second.skipped) == (0, 3)


# --- recycling, environment and the protocol -----------------------------------------


def test_only_big_members_recycle_their_process(tmp_path: Path) -> None:
    jobs = _jobs(tmp_path, [5, 50, 400, 800])
    fake = _FakeRunner(_costs(jobs))
    _decode_pool.run_jobs(jobs, "sia-pa", workers=2, budget=10**12, runner=fake)
    for job in jobs:
        assert fake.recycled[job.path.name] == (job.cost > _decode_pool.RECYCLE_BYTES)
    assert fake.recycled["m0.dbc"] is False and fake.recycled["m3.dbc"] is True


def test_a_recycled_process_exits_before_the_member_is_reported(
    tmp_path: Path,
) -> None:
    runner = _decode_pool.SubprocessRunner(1)
    try:
        first = runner._all[0]
        out = tmp_path / "a.parquet"
        error, _ = runner.run(FIXTURE_DBC, "sim-do-cid10", out, recycle=True)
        assert error is None and out.exists()
        # the old process is gone by the time run() returns, and another took its place
        assert first.process.poll() is not None
        assert runner.spawned == 2
        second = runner._free.queue[0]
        assert second is not first and second.process.poll() is None
        assert second.process.pid != first.process.pid
        # without recycle the same process serves the next member
        runner.run(FIXTURE_DBC, "sim-do-cid10", tmp_path / "b.parquet")
        assert runner.spawned == 2 and runner._free.queue[0] is second
    finally:
        runner.close()
    assert all(w.process.poll() is not None for w in runner._all)


def test_a_failed_respawn_keeps_the_member_and_sends_the_next_to_serial(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    runner = _decode_pool.SubprocessRunner(1)
    try:

        def no_fork() -> None:
            raise OSError(12, "Cannot allocate memory")

        monkeypatch.setattr(runner, "_spawn", no_fork)
        out = tmp_path / "a.parquet"
        error, _ = runner.run(FIXTURE_DBC, "sim-do-cid10", out, recycle=True)
        assert error is None and out.exists()
        with pytest.raises(WorkerDied):
            runner.run(FIXTURE_DBC, "sim-do-cid10", tmp_path / "b.parquet")
    finally:
        runner.close()
    assert all(w.process.poll() is not None for w in runner._all)


def test_worker_env_inherits_tmpdir_and_limits_polars_threads(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setenv("TMPDIR", str(tmp_path))
    monkeypatch.delenv("POLARS_MAX_THREADS", raising=False)
    monkeypatch.delenv("RAYON_NUM_THREADS", raising=False)
    env = _decode_pool.worker_env()
    assert env["TMPDIR"] == str(tmp_path) and env["POLARS_MAX_THREADS"] == "2"
    assert env["RAYON_NUM_THREADS"] == "2"
    monkeypatch.setenv("POLARS_MAX_THREADS", "5")
    monkeypatch.setenv("RAYON_NUM_THREADS", "3")
    assert _decode_pool.worker_env()["POLARS_MAX_THREADS"] == "5"
    assert _decode_pool.worker_env()["RAYON_NUM_THREADS"] == "3"


def test_worker_temporaries_go_to_tmpdir_and_are_removed(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    tmp = tmp_path / "tmpdir"
    tmp.mkdir()
    monkeypatch.setenv("TMPDIR", str(tmp))
    junk = tmp_path / "DOSP1996.dbc"
    junk.write_bytes(b"isto nao e um dbc")
    runner = _decode_pool.SubprocessRunner(1)
    try:
        assert (
            runner.run(FIXTURE_DBC, "sim-do-cid10", tmp_path / "ok.parquet")[0] is None
        )
        assert runner.run(junk, "sim-do-cid10", tmp_path / "bad.parquet")[0]
    finally:
        runner.close()
    # the decompressed .dbf and the chunk folders lived in TMPDIR and are gone
    assert list(tmp.iterdir()) == []


@pytest.mark.parametrize(
    "script",
    [
        "print('isto nao e json', flush=True)",
        'print(\'{"sem": "campos"}\', flush=True)',
        'print(\'{"error": null, "records": [[1]]}\', flush=True)',
    ],
)
def test_a_bad_reply_is_a_dead_worker(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, script: str
) -> None:
    code = f"import sys; sys.stdin.readline(); {script}; sys.stdin.read()"
    monkeypatch.setattr(_decode_pool, "_WORKER_CODE", code)
    runner = _decode_pool.SubprocessRunner(1)
    try:
        with pytest.raises(WorkerDied):
            runner.run(FIXTURE_DBC, "sim-do-cid10", tmp_path / "o.parquet")
        assert runner._all[0].process.poll() is not None  # killed, not left around
    finally:
        runner.close()


def test_a_misbehaving_worker_falls_back_to_the_serial_path(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, force_pool: None
) -> None:
    raw = tmp_path / "raw"
    _period(raw, ("AC", "RO", "SP"))
    monkeypatch.setenv(_decode_pool.WORKERS_ENV, "2")
    monkeypatch.setattr(
        _decode_pool,
        "_WORKER_CODE",
        "import sys; sys.stdin.readline(); print('lixo', flush=True); sys.stdin.read()",
    )
    res = _convert(raw, tmp_path / "lake")
    assert not res.errors, res.errors
    assert (res.converted, res.skipped) == (3, 0)
    assert _read_group(tmp_path / "lake").height == 3 * 2263


# --- the memory the cgroup still has -----------------------------------------------


def _fake_cgroup(
    tmp_path: Path, levels: dict[str, dict[str, str]], leaf: str
) -> tuple[Path, Path]:
    proc, root = tmp_path / "proc", tmp_path / "cg"
    (proc / "self").mkdir(parents=True)
    (proc / "self" / "cgroup").write_text(f"0::{leaf}\n")
    for rel, files in levels.items():
        node = root / rel.strip("/")
        node.mkdir(parents=True, exist_ok=True)
        for name, text in files.items():
            (node / name).write_text(text)
    return proc, root


def test_cgroup_headroom_takes_the_tightest_limit_without_the_file_cache(
    tmp_path: Path,
) -> None:
    gb = 2**30
    proc, root = _fake_cgroup(
        tmp_path,
        {
            "user.slice": {
                "memory.max": str(22 * gb),
                "memory.current": str(20 * gb),
                # 15 GB of cache, 1 GB of it tmpfs and dirty/active pages: only the
                # 14 GB of inactive_file count as reclaimable
                "memory.stat": (
                    f"anon {5 * gb}\nfile {15 * gb}\nshmem {1 * gb}\n"
                    f"active_file {1 * gb}\ninactive_file {14 * gb}\n"
                    f"file_dirty {2 * gb}\n"
                ),
            },
            "user.slice/svc": {"memory.max": "max", "memory.current": str(2 * gb)},
        },
        "/user.slice/svc",
    )
    # used = 20 - 14 = 6 GB of 22 -> 16 GB (the leaf has no limit)
    assert _decode_pool.cgroup_headroom(proc, root) == 16 * gb


def test_cgroup_headroom_is_none_without_a_limit_or_cgroup_v2(tmp_path: Path) -> None:
    proc, root = _fake_cgroup(
        tmp_path, {"a": {"memory.max": "max", "memory.current": "1"}}, "/a"
    )
    assert _decode_pool.cgroup_headroom(proc, root) is None
    (proc / "self" / "cgroup").write_text("12:memory:/a\n")
    assert _decode_pool.cgroup_headroom(proc, root) is None
    assert _decode_pool.cgroup_headroom(tmp_path / "nada", root) is None


def test_meminfo_available(tmp_path: Path) -> None:
    (tmp_path / "meminfo").write_text("MemTotal: 100 kB\nMemAvailable:    2048 kB\n")
    assert _decode_pool.meminfo_available(tmp_path) == 2048 * 1024
    assert _decode_pool.meminfo_available(tmp_path / "x") is None


def test_margin_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv(_decode_pool.MARGIN_ENV, raising=False)
    assert _decode_pool.configured_margin() == _decode_pool.DEFAULT_MARGIN_BYTES
    monkeypatch.setenv(_decode_pool.MARGIN_ENV, "512")
    assert _decode_pool.configured_margin() == 512 * MB
    monkeypatch.setenv(_decode_pool.MARGIN_ENV, "-1")
    assert _decode_pool.configured_margin() is None
    monkeypatch.setenv(_decode_pool.MARGIN_ENV, "x")
    assert _decode_pool.configured_margin() == _decode_pool.DEFAULT_MARGIN_BYTES


def test_low_headroom_drops_the_pool_to_one_process(tmp_path: Path) -> None:
    jobs = _jobs(tmp_path, [100] * 6)
    fake = _FakeRunner(_costs(jobs))
    out = _decode_pool.run_jobs(
        jobs,
        "sia-pa",
        workers=4,
        budget=10**12,
        runner=fake,
        headroom=lambda: 0,
        margin=3 * 2**30,
    )
    assert all(o == Outcome() for o in out.values())
    assert fake.max_running == 1  # the first one always goes; nobody joins it


def test_ample_headroom_lets_the_pool_run_wide(tmp_path: Path) -> None:
    jobs = _jobs(tmp_path, [100] * 6)
    fake = _FakeRunner(_costs(jobs))
    _decode_pool.run_jobs(
        jobs,
        "sia-pa",
        workers=4,
        budget=10**12,
        runner=fake,
        headroom=lambda: 10**13,
        margin=3 * 2**30,
    )
    assert fake.max_running == 4


def test_a_member_waits_for_the_headroom_and_goes_when_it_grows(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(_decode_pool, "GATE_POLL_SECONDS", 0.02)
    jobs = _jobs(tmp_path, [100, 100])
    fake = _FakeRunner(_costs(jobs), delay=0.5)
    reads = []

    def room() -> int:
        reads.append(1)
        return 0 if len(reads) < 5 else 10**13  # others release memory meanwhile

    _decode_pool.run_jobs(
        jobs,
        "sia-pa",
        workers=2,
        budget=10**12,
        runner=fake,
        headroom=room,
        margin=0,
    )
    assert len(reads) >= 5  # it kept asking while the first one ran
    assert fake.max_running == 2  # and joined as soon as there was room


def test_the_headroom_counts_what_the_running_members_will_still_grow(
    tmp_path: Path,
) -> None:
    jobs = _jobs(tmp_path, [100, 100])
    cost = jobs[0].cost
    fake = _FakeRunner(_costs(jobs), delay=0.05)
    # room for one more member and the margin, but not for half of the other one's peak
    _decode_pool.run_jobs(
        jobs,
        "sia-pa",
        workers=2,
        budget=10**12,
        runner=fake,
        headroom=lambda: cost + 1000 + int(_decode_pool.IN_FLIGHT_SHARE * cost) - 1,
        margin=1000,
    )
    assert fake.max_running == 1


def _chunks(*frames: pl.DataFrame):
    def fake(path: Path, dataset_id: str):
        yield from frames

    return fake


def _same_bytes_as_in_memory(tmp_path: Path, frames: list[pl.DataFrame]) -> bool:
    """O fluxo grava o mesmo arquivo que ``write_member_parquet`` do quadro junto."""
    streamed = tmp_path / "stream.parquet"
    assert _decode_pool.stream_member_parquet(Path("x.dbc"), "ds", streamed)
    whole = tmp_path / "whole.parquet"
    _decode_pool.write_member_parquet(
        pl.concat(frames, how="diagonal_relaxed", rechunk=False), whole
    )
    return streamed.read_bytes() == whole.read_bytes()


def test_stream_member_parquet_has_the_bytes_of_the_in_memory_write(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    frames = [
        pl.DataFrame({"a": range(n, n + 70_000), "b": [str(i) for i in range(70_000)]})
        for n in (0, 70_000, 140_000, 210_000, 280_000)
    ]
    monkeypatch.setattr(_decode_pool, "_member_frames", _chunks(*frames))
    assert _same_bytes_as_in_memory(tmp_path, frames)


def test_stream_member_parquet_gives_up_when_the_chunk_types_differ(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    frames = [pl.DataFrame({"a": [1, 2]}), pl.DataFrame({"a": ["x"]})]
    monkeypatch.setattr(_decode_pool, "_member_frames", _chunks(*frames))
    out = tmp_path / "o.parquet"
    assert _decode_pool.stream_member_parquet(Path("x.dbc"), "ds", out) is False
    assert not out.exists()


def test_stream_member_parquet_without_chunks_leaves_it_to_the_caller(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(_decode_pool, "_member_frames", _chunks())
    out = tmp_path / "o.parquet"
    assert _decode_pool.stream_member_parquet(Path("x.dbc"), "ds", out) is False
    assert not out.exists()


def test_stream_member_parquet_raises_the_readers_own_error(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def broken(path: Path, dataset_id: str):
        yield pl.DataFrame({"a": [1]})
        raise ValueError("Valores fora do formato esperado: DT_X")

    monkeypatch.setattr(_decode_pool, "_member_frames", broken)
    out = tmp_path / "o.parquet"
    with pytest.raises(ValueError, match="Valores fora do formato esperado"):
        _decode_pool.stream_member_parquet(Path("x.dbc"), "ds", out)
    assert not out.exists()


# --- types that diverge between pieces ---------------------------------------------


def _frames_of(*frames: pl.DataFrame):
    return _chunks(*frames)


def _hints(monkeypatch: pytest.MonkeyPatch, hints: dict) -> list[list[str]]:
    asked: list[list[str]] = []

    def types(path: Path, dataset_id: str, columns):
        asked.append(list(columns))
        return {c: hints[c] for c in columns if c in hints}

    monkeypatch.setattr(_decode_pool, "null_column_types", types)
    return asked


def _date_frames(null_first: bool) -> list[pl.DataFrame]:
    import datetime as dt

    empty = pl.DataFrame({"a": [1, 2], "d": pl.Series([None, None], dtype=pl.Null)})
    typed = pl.DataFrame({"a": [3], "d": [dt.date(2024, 1, 2)]})
    return [empty, typed] if null_first else [typed, empty]


@pytest.mark.parametrize("null_first", [True, False])
def test_a_null_piece_next_to_a_typed_one_streams_with_the_bytes_of_memory(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, null_first: bool
) -> None:
    frames = _date_frames(null_first)
    monkeypatch.setattr(_decode_pool, "_member_frames", _chunks(*frames))
    _hints(monkeypatch, {"d": pl.Date})
    assert _same_bytes_as_in_memory(tmp_path, frames)
    out = pl.read_parquet(tmp_path / "stream.parquet")
    assert out.schema["d"] == pl.Date
    assert out["a"].to_list() == ([1, 2, 3] if null_first else [3, 1, 2])


def test_a_null_column_in_every_piece_stays_null(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # The header says Date, but no piece had a value: memory gives a Null column.
    empty = [
        pl.DataFrame(
            {"a": range(n, n + 70_000), "d": pl.Series([None] * 70_000, dtype=pl.Null)}
        )
        for n in (0, 70_000, 140_000)
    ]
    monkeypatch.setattr(_decode_pool, "_member_frames", _chunks(*empty))
    _hints(monkeypatch, {"d": pl.Date})
    assert _same_bytes_as_in_memory(tmp_path, empty)
    assert pl.read_parquet(tmp_path / "stream.parquet").schema["d"] == pl.Null


def test_the_header_is_only_read_when_a_piece_has_a_null_column(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    typed = [pl.DataFrame({"a": [1]}), pl.DataFrame({"a": [2]})]
    monkeypatch.setattr(_decode_pool, "_member_frames", _chunks(*typed))
    asked = _hints(monkeypatch, {})
    assert _decode_pool.stream_member(Path("x.dbc"), "ds", tmp_path / "o.parquet") == (
        _decode_pool.STREAMED
    )
    # a single piece with a Null column is written as it is (no second piece to
    # type it): the same Parquet as in memory
    single = [_date_frames(True)[0]]
    monkeypatch.setattr(_decode_pool, "_member_frames", _chunks(*single))
    assert _same_bytes_as_in_memory(tmp_path, single)
    assert asked == []


def test_a_null_column_the_header_cannot_type_is_a_real_drift(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(_decode_pool, "_member_frames", _chunks(*_date_frames(True)))
    _hints(monkeypatch, {})
    out = tmp_path / "o.parquet"
    assert _decode_pool.stream_member(Path("x.dbc"), "ds", out) == _decode_pool.DRIFT
    assert not out.exists()


def test_concrete_types_that_differ_are_a_drift_without_a_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    frames = [pl.DataFrame({"a": [1, 2]}), pl.DataFrame({"a": ["x"]})]
    monkeypatch.setattr(_decode_pool, "_member_frames", _chunks(*frames))
    out = tmp_path / "o.parquet"
    assert _decode_pool.stream_member(Path("x.dbc"), "ds", out) == _decode_pool.DRIFT
    assert not out.exists()
    assert list(tmp_path.iterdir()) == []


def test_write_member_without_memory_asks_for_it_on_a_real_drift(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    frames = [pl.DataFrame({"a": [1, 2]}), pl.DataFrame({"a": ["x"]})]
    monkeypatch.setattr(_decode_pool, "_member_frames", _chunks(*frames))
    out = tmp_path / "o.parquet"
    with pytest.raises(_decode_pool.NeedsMemory):
        _decode_pool.write_member(Path("x.dbc"), "ds", out, memory=False)
    assert not out.exists()
    # with memory allowed it falls to the whole-member path, as before
    monkeypatch.setattr(
        _decode_pool,
        "decode_frame",
        lambda p, d: pl.concat(frames, how="vertical_relaxed"),
    )
    _decode_pool.write_member(Path("x.dbc"), "ds", out)
    assert pl.read_parquet(out)["a"].to_list() == ["1", "2", "x"]


def test_decode_to_parquet_reports_the_need_for_memory_without_warnings(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def needs(path: Path, dataset_id: str, out: Path, *, memory: bool = True) -> None:
        out.write_bytes(b"partial")
        logging.getLogger("datasus_fetcher.reader").warning("repeated later")
        raise _decode_pool.NeedsMemory

    monkeypatch.setattr(_decode_pool, "write_member", needs)
    out = tmp_path / "o.parquet"
    error, records = _decode_pool.decode_to_parquet("x.dbc", "ds", str(out), False)
    assert error == _decode_pool.NEEDS_MEMORY and records == []
    assert not out.exists()


# --- the member that only fits in memory is charged for it --------------------------


class _DriftingRunner(_FakeRunner):
    """The first try of ``drifting`` asks for memory; the second one decodes."""

    def __init__(self, costs: dict[Path, int], drifting: set[str], **kw) -> None:
        super().__init__(costs, **kw)
        self.drifting = drifting
        self.tries: list[tuple[str, bool]] = []

    def run(self, path, dataset_id, out, recycle=False, memory=False):
        self.tries.append((path.name, memory))
        if path.name in self.drifting and not memory:
            raise _decode_pool.NeedsMemory
        return super().run(path, dataset_id, out, recycle)


def test_in_memory_cost_is_the_whole_member_not_a_piece(tmp_path: Path) -> None:
    job = Job(tmp_path / "a.dbc", tmp_path / "a.parquet", 2000 * MB, 5_000_000)
    whole = job.in_memory_job()
    assert whole.in_memory and whole.path == job.path
    # never less than the streamed cost, and the .dbf model when there are no cells
    assert whole.cost >= job.cost
    assert whole.cost == _decode_pool.estimate_peak_bytes(2000 * MB, member_cells=0)
    assert whole.cost > 3 * job.cost
    # sinan-deng 2024: 6.6 million rows by 122 fields; more than 16 GB measured
    deng = Job(tmp_path / "d.dbc", tmp_path / "d.parquet", 2040 * MB, 12_500_000)
    assert deng.cost < 3000 * MB
    full = Job(*(deng.path, deng.out), 2040 * MB, 12_500_000, 794_000_000)
    assert full.in_memory_job().cost >= 16_000 * MB


def test_a_drifting_member_is_requeued_at_its_in_memory_cost_and_runs_alone(
    tmp_path: Path,
) -> None:
    jobs = [
        Job(
            tmp_path / f"m{i}.dbc",
            tmp_path / f"m{i}.parquet",
            50 * MB,
            1_000_000,
            80_000_000,
        )
        for i in range(6)
    ]
    fake = _DriftingRunner(_costs(jobs), {"m2.dbc"}, delay=0.1)
    # the member's streamed cost fits two at a time, its in-memory cost does not fit
    # with anyone
    budget = 2 * jobs[0].cost + 1
    assert jobs[2].in_memory_job().cost > budget
    out = _decode_pool.run_jobs(
        jobs, "sinan-deng", workers=3, budget=budget, runner=fake, margin=-1
    )
    assert all(o == Outcome() for o in out.values()) and len(out) == 6
    assert fake.tries.count(("m2.dbc", False)) == 1
    assert fake.tries.count(("m2.dbc", True)) == 1
    # the second try ran with nobody else in flight
    in_memory_run = [t for t in fake.together if jobs[2].path in t][-1]
    assert in_memory_run == frozenset({jobs[2].path})
    assert fake.closed and not fake.terminated


def test_a_member_that_drifts_in_memory_too_is_reported_not_requeued_forever(
    tmp_path: Path,
) -> None:
    jobs = _jobs(tmp_path, [10, 10])

    class Always(_FakeRunner):
        def run(self, path, dataset_id, out, recycle=False, memory=False):
            if path.name == "m0.dbc" and memory:
                return "boom", []
            if path.name == "m0.dbc":
                raise _decode_pool.NeedsMemory
            return super().run(path, dataset_id, out, recycle)

    out = _decode_pool.run_jobs(
        jobs, "ds", workers=2, budget=10**12, runner=Always(_costs(jobs)), margin=-1
    )
    assert out[jobs[0].path] == Outcome(error="boom")
    assert out[jobs[1].path] == Outcome()


# --- the real processes, on a DBF whose pieces diverge -----------------------------


def _drifting_dbf(path: Path, blank_pieces: int) -> Path:
    from tests.test_reader_strict import make_dbf

    fields = [("N_X", "N", 5, 0), ("DT_X", "D", 8, 0), ("TXT", "C", 10, 0)]
    rows = []
    for i in range(300):
        blank = i < blank_pieces * 50
        rows.append((i if not blank else "", "********" if blank else "20240102", "t"))
    return make_dbf(path, fields, rows)


def _small_pieces(monkeypatch: pytest.MonkeyPatch) -> None:
    """Pieces of ~50 records (a record here has 24 bytes)."""

    def frames(path: Path, dataset_id: str):
        return reader.iter_dbf_frames(
            path,
            chunk_bytes=1200,
            transform=lambda f: reader.wrangle_datasus(
                f, dataset=dataset_id, lowercase=True
            ),
        )

    monkeypatch.setattr(_decode_pool, "_member_frames", frames)


@pytest.mark.parametrize("blank_pieces", [1, 3, 6])
def test_a_dbf_with_blank_pieces_streams_like_memory(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, blank_pieces: int
) -> None:
    dbf = _drifting_dbf(tmp_path / "m.dbf", blank_pieces)
    _small_pieces(monkeypatch)
    pieces = list(_decode_pool._member_frames(dbf, "sinan-viol"))
    assert len(pieces) == 6
    hinted = _decode_pool.null_column_types(dbf, "sinan-viol", ["dt_x", "n_x"])
    assert hinted == {"dt_x": pl.Date, "n_x": pl.Int64}
    # the first pieces have no values: the Null of the dbfread's reading
    assert pieces[0].schema["dt_x"] == pl.Null
    out = tmp_path / "s.parquet"
    restored: list[list[str]] = []
    real = _decode_pool._restore_null_columns
    monkeypatch.setattr(
        _decode_pool,
        "_restore_null_columns",
        lambda path, columns: (restored.append(columns), real(path, columns))[1],
    )
    assert _decode_pool.stream_member(dbf, "sinan-viol", out) == _decode_pool.STREAMED
    # only the column that never got a value is turned back into Null
    assert restored == ([["dt_x", "n_x"]] if blank_pieces == 6 else [])
    whole = tmp_path / "w.parquet"
    _decode_pool.write_member_parquet(
        pl.concat(pieces, how="diagonal_relaxed", rechunk=False), whole
    )
    assert out.read_bytes() == whole.read_bytes()
    schema = pl.read_parquet(out).schema
    assert schema["dt_x"] == (pl.Null if blank_pieces == 6 else pl.Date)


def test_the_worker_streams_the_blank_pieces_and_never_asks_for_memory(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    dbf = _drifting_dbf(tmp_path / "m.dbf", 2)
    _small_pieces(monkeypatch)
    out = tmp_path / "o.parquet"
    assert (
        _decode_pool.decode_to_parquet(str(dbf), "sinan-viol", str(out), False)[0]
        is None
    )
    assert pl.read_parquet(out).height == 300


def test_the_runner_raises_needs_memory_and_keeps_the_process(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A stand-in worker that answers the protocol: it asks for memory unless the
    # task says it may use it.
    monkeypatch.setattr(
        _decode_pool,
        "_WORKER_CODE",
        "import sys, json\n"
        "for line in sys.stdin:\n"
        "    task = json.loads(line)\n"
        "    error = None if task['memory'] else '\\x00needs-memory'\n"
        "    print(json.dumps({'error': error, 'records': []}), flush=True)\n",
    )
    runner = _decode_pool.SubprocessRunner(1)
    try:
        out = tmp_path / "o.parquet"
        with pytest.raises(_decode_pool.NeedsMemory):
            runner.run(Path("x.dbc"), "ds", out)
        # the same process serves the retry, with memory allowed
        assert runner.run(Path("x.dbc"), "ds", out, memory=True) == (None, [])
        assert runner.spawned == 1
        with pytest.raises(_decode_pool.NeedsMemory):
            runner.run(Path("x.dbc"), "ds", out, recycle=True)
        assert runner.spawned == 2  # a recycled process leaves, another is born
    finally:
        runner.close()


# --- the in-memory member waits for free memory --------------------------------------


def _in_memory_job(tmp_path: Path, name: str = "big") -> Job:
    return Job(
        tmp_path / f"{name}.dbc",
        tmp_path / f"{name}.parquet",
        100 * MB,
        1_000_000,
        10_000_000,
        in_memory=True,
    )


def test_the_in_memory_member_waits_for_the_headroom_to_cover_its_peak(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(_decode_pool, "GATE_POLL_SECONDS", 0.01)
    job = _in_memory_job(tmp_path)
    reads: list[int] = []

    def room() -> int:
        reads.append(1)
        return job.cost - 1 if len(reads) < 6 else job.cost  # memory frees up

    fake = _FakeRunner(_costs([job]), delay=0)
    _decode_pool.run_jobs(
        [job], "ds", workers=1, budget=10**13, runner=fake, headroom=room, margin=0
    )
    assert len(reads) == 6  # it asked until the headroom covered the whole peak
    assert fake.order == ["big.dbc"]


def test_the_wait_is_for_the_ceiling_when_it_is_lower_than_the_peak(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(_decode_pool, "GATE_POLL_SECONDS", 0.01)
    job = _in_memory_job(tmp_path)
    ceiling = job.cost // 2
    reads: list[int] = []

    def room() -> int:
        reads.append(1)
        return ceiling if len(reads) > 2 else 0

    fake = _FakeRunner(_costs([job]), delay=0)
    _decode_pool.run_jobs(
        [job], "ds", workers=1, budget=ceiling, runner=fake, headroom=room, margin=0
    )
    assert len(reads) == 3 and fake.order == ["big.dbc"]


def test_the_in_memory_member_runs_anyway_after_the_deadline(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    monkeypatch.setattr(_decode_pool, "GATE_POLL_SECONDS", 0.01)
    monkeypatch.setattr(_decode_pool, "IN_MEMORY_WAIT_SECONDS", 0.05)
    job = _in_memory_job(tmp_path)
    fake = _FakeRunner(_costs([job]), delay=0)
    with caplog.at_level(logging.WARNING):
        out = _decode_pool.run_jobs(
            [job],
            "ds",
            workers=1,
            budget=10**13,
            runner=fake,
            headroom=lambda: 0,  # never any room
            margin=0,
        )
    assert out[job.path] == Outcome() and fake.order == ["big.dbc"]
    assert "decodificando assim mesmo" in caplog.text


def test_the_wait_does_not_hold_back_the_other_members(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(_decode_pool, "GATE_POLL_SECONDS", 0.01)
    big = _in_memory_job(tmp_path)
    small = Job(tmp_path / "s.dbc", tmp_path / "s.parquet", 1 * MB)
    fake = _FakeRunner(_costs([big, small]), delay=0)

    def room() -> int:
        # only enough once the small member is out of the way
        return big.cost if "s.dbc" in fake.order else 0

    _decode_pool.run_jobs(
        [big, small],
        "ds",
        workers=2,
        budget=10**13,
        runner=fake,
        headroom=room,
        margin=0,
    )
    assert fake.order == ["s.dbc", "big.dbc"]


def test_without_the_memory_check_the_in_memory_member_does_not_wait(
    tmp_path: Path,
) -> None:
    job = _in_memory_job(tmp_path)
    fake = _FakeRunner(_costs([job]), delay=0)
    out = _decode_pool.run_jobs(
        [job],
        "ds",
        workers=1,
        budget=10**13,
        runner=fake,
        headroom=lambda: 0,
        margin=None,
    )
    assert out[job.path] == Outcome()


# --- the pool asks for memory directly, without reading the member again --------------


def test_memory_true_goes_straight_to_the_whole_member(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    frame = pl.DataFrame({"a": [1, 2]})

    def never(*args, **kwargs):
        raise AssertionError("the stream was read again")

    monkeypatch.setattr(_decode_pool, "stream_member", never)
    monkeypatch.setattr(_decode_pool, "decode_frame", lambda p, d: frame)
    out = tmp_path / "o.parquet"
    _decode_pool.write_member(Path("x.dbc"), "ds", out, memory=True)
    assert pl.read_parquet(out)["a"].to_list() == [1, 2]
    error, _ = _decode_pool.decode_to_parquet("x.dbc", "ds", str(out), True)
    assert error is None


# --- real processes on a DBF whose pieces really diverge -----------------------------

# A worker like the real one, but reading the .dbf in small pieces.
_SMALL_PIECES_WORKER = (
    "import json, sys; sys.path[:] = json.loads(sys.argv[1])\n"
    "from datasus_fetcher import _decode_pool as dp, reader\n"
    "dp._member_frames = lambda path, ds: reader.iter_dbf_frames(\n"
    "    path, chunk_bytes=1200, transform=lambda f: reader.wrangle_datasus(\n"
    "        f, dataset=ds, lowercase=True))\n"
    "dp.worker_main()\n"
)


def _wide_decimal_dbf(path: Path) -> Path:
    """``N(6,3)``: the first pieces fit ``Decimal(6,3)``, the last has ``3415.0``."""
    from tests.test_reader_strict import make_dbf

    rows = [("1.500",)] * 700 + [("3415.0",)] * 100
    return make_dbf(path, [("PESO", "N", 6, 3)], rows)


def test_real_worker_asks_for_memory_and_the_retry_decodes_the_whole_member(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(_decode_pool, "_WORKER_CODE", _SMALL_PIECES_WORKER)
    dbf = _wide_decimal_dbf(tmp_path / "m.dbf")
    runner = _decode_pool.SubprocessRunner(1)
    try:
        out = tmp_path / "o.parquet"
        with pytest.raises(_decode_pool.NeedsMemory):
            runner.run(dbf, "sinan-viol", out)
        assert not out.exists()
        assert runner.run(dbf, "sinan-viol", out, memory=True) == (None, [])
        frame = pl.read_parquet(out)
        assert frame.height == 800
        assert frame.schema["peso"] == pl.Decimal(38, 3)
        assert runner.spawned == 1
    finally:
        runner.close()


def test_run_jobs_with_real_processes_requeues_the_drifting_member(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(_decode_pool, "_WORKER_CODE", _SMALL_PIECES_WORKER)
    monkeypatch.setattr(_decode_pool, "GATE_POLL_SECONDS", 0.05)
    drifting = _wide_decimal_dbf(tmp_path / "m.dbf")
    job = Job(
        drifting,
        tmp_path / "m.parquet",
        drifting.stat().st_size,
        _decode_pool.estimate_piece_cells(drifting),
        _decode_pool.estimate_member_cells(drifting),
    )
    out = _decode_pool.run_jobs(
        [job], "sinan-viol", workers=1, budget=10**12, margin=-1
    )
    assert out[drifting] == Outcome()
    assert pl.read_parquet(job.out).schema["peso"] == pl.Decimal(38, 3)


def test_fallback_with_the_real_pool_decodes_twice_in_processes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, force_pool: None
) -> None:
    raw = tmp_path / "raw"
    _period(raw, ("AC", "RO", "SP"))
    monkeypatch.setenv(_decode_pool.WORKERS_ENV, "2")
    pools: list[_decode_pool.SubprocessRunner] = []
    real_runner = _decode_pool.SubprocessRunner

    def counting(workers: int) -> _decode_pool.SubprocessRunner:
        pools.append(real_runner(workers))
        return pools[-1]

    monkeypatch.setattr(_decode_pool, "SubprocessRunner", counting)
    real = lake_module.LakeWriter.write_group
    calls: list[object] = []

    def refuses_bare(self, *args, **kwargs):
        calls.append(kwargs.get("schema"))
        if kwargs.get("schema") is None:
            raise lake_module.LakeError(
                "x: column 'a' is BIGINT but the group has VARCHAR; "
                "declare the type in `schema`"
            )
        return real(self, *args, **kwargs)

    monkeypatch.setattr(lake_module.LakeWriter, "write_group", refuses_bare)
    res = _convert(raw, tmp_path / "lake")
    assert not res.errors, res.errors
    assert (res.converted, res.skipped, res.fallbacks) == (3, 0, 1)
    assert len(pools) == 2  # the period, then the period again for the fallback
    assert calls[0] is None and isinstance(calls[1], dict)
    assert _read_group(tmp_path / "lake").height == 3 * 2263
