"""Tests for the metadata-first listing (datasus-metadata snapshot)."""

import datetime as dt
import json
import os
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

import pytest

from datasus_fetcher import snapshot

RECORD = {
    "filename": "RDAC2401.dbc",
    "full_path": "/dissemin/publicos/SIHSUS/200801_/Dados/RDAC2401.dbc",
    "datetime": "2024-03-01T10:00:00",
    "extension": "dbc",
    "size": 123,
    "dataset": "sih-rd",
    "partition": {"uf": "ac", "year": 2024, "month": 1, "subpartition": None},
    "preliminary": False,
}
DOC = {
    "filename": "doc.pdf",
    "full_path": "/x/doc.pdf",
    "datetime": "2024-01-02T03:04:00",
    "extension": "pdf",
    "size": 9,
    "dataset": "sih-rd",
}


class SnapshotTestCase(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.base = Path(self._tmp.name)

    def write(self, kind: str, dataset: str, payload, age_h: float = 1.0) -> Path:
        path = self.base / kind / f"{dataset}.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            payload if isinstance(payload, str) else json.dumps(payload),
            encoding="utf-8",
        )
        mtime = time.time() - age_h * 3600
        os.utime(path, (mtime, mtime))
        return path


class TestSnapshotLoading(SnapshotTestCase):
    def test_fresh_snapshot_returns_remote_files(self):
        self.write("data", "sih-rd", [RECORD])
        files = snapshot.snapshot_data_files("sih-rd", base_dir=self.base)
        self.assertEqual(len(files), 1)
        f = files[0]
        self.assertEqual(f.filename, "RDAC2401.dbc")
        self.assertEqual(f.datetime, dt.datetime(2024, 3, 1, 10, 0))
        self.assertEqual(f.dataset, "sih-rd")
        self.assertEqual(str(f.partition), "202401-ac")

    def test_stale_snapshot_returns_none(self):
        self.write("data", "sih-rd", [RECORD], age_h=40)
        self.assertIsNone(snapshot.snapshot_data_files("sih-rd", base_dir=self.base))

    def test_max_age_is_configurable(self):
        self.write("data", "sih-rd", [RECORD], age_h=40)
        files = snapshot.snapshot_data_files("sih-rd", base_dir=self.base, max_age=48)
        self.assertEqual(len(files), 1)

    def test_missing_file_returns_none(self):
        self.assertIsNone(snapshot.snapshot_data_files("sih-rd", base_dir=self.base))

    def test_invalid_json_returns_none(self):
        self.write("data", "sih-rd", "{not json")
        self.assertIsNone(snapshot.snapshot_data_files("sih-rd", base_dir=self.base))

    def test_fresh_empty_snapshot_is_not_truth(self):
        # lista vazia recente: o coletor pode ter falhado; cai no FTP
        self.write("data", "sih-rd", [])
        self.assertIsNone(snapshot.snapshot_data_files("sih-rd", base_dir=self.base))
        self.write("documentation", "sih-rd", [])
        self.assertIsNone(
            snapshot.snapshot_support_files("doc", "sih-rd", base_dir=self.base)
        )

    def test_malformed_records_return_none(self):
        self.write("data", "sih-rd", [{"filename": "x"}])
        self.assertIsNone(snapshot.snapshot_data_files("sih-rd", base_dir=self.base))

    def test_unconfigured_returns_none(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop(snapshot.ENV_DIR, None)
            self.assertIsNone(snapshot.snapshot_data_files("sih-rd"))

    def test_env_configuration(self):
        self.write("data", "sih-rd", [RECORD], age_h=40)
        env = {snapshot.ENV_DIR: str(self.base), snapshot.ENV_MAX_AGE: "48"}
        with mock.patch.dict(os.environ, env):
            self.assertEqual(len(snapshot.snapshot_data_files("sih-rd")), 1)

    def test_subpartition_maps_to_version(self):
        rec = {
            **RECORD,
            "partition": {"uf": "ac", "year": 2024, "month": 1, "subpartition": "a"},
        }
        self.write("data", "sih-rd", [rec])
        f = snapshot.snapshot_data_files("sih-rd", base_dir=self.base)[0]
        self.assertEqual(f.partition.version, "a")

    def test_support_files(self):
        self.write("documentation", "sih-rd", [DOC])
        out = snapshot.snapshot_support_files("doc", "sih-rd", base_dir=self.base)
        self.assertEqual(out[0]["datetime"], dt.datetime(2024, 1, 2, 3, 4))


class TestListDatasetsMetadataFirst(SnapshotTestCase):
    def setUp(self):
        super().setUp()
        pytest.importorskip("typer")
        from datasus_fetcher import plugin as _plugin

        self.plugin = _plugin

    def _env(self):
        return mock.patch.dict(os.environ, {snapshot.ENV_DIR: str(self.base)})

    def test_fresh_snapshot_skips_ftp(self):
        self.write("data", "sih-rd", [RECORD])
        with (
            self._env(),
            mock.patch.object(self.plugin, "_get_ftp") as get_ftp,
            mock.patch.object(self.plugin.fetcher, "list_dataset_files") as ftp_list,
        ):
            entries = self.plugin.datasus_list_datasets("sih-rd")
        get_ftp.assert_not_called()
        ftp_list.assert_not_called()
        data = [e for e in entries if e["type"] == "data"]
        self.assertEqual([e["id"] for e in data], ["RDAC2401.dbc"])
        self.assertEqual(data[0]["size"], 123)

    def test_empty_snapshot_falls_back_to_ftp(self):
        self.write("data", "sih-rd", [])
        with (
            self._env(),
            mock.patch.object(self.plugin, "_get_ftp"),
            mock.patch.object(
                self.plugin.fetcher, "list_dataset_files", return_value=[]
            ) as ftp_list,
        ):
            self.plugin.datasus_list_datasets("sih-rd")
        ftp_list.assert_called_once()

    def test_stale_snapshot_falls_back_to_ftp(self):
        self.write("data", "sih-rd", [RECORD], age_h=40)
        with (
            self._env(),
            mock.patch.object(self.plugin, "_get_ftp", return_value="ftp") as get_ftp,
            mock.patch.object(
                self.plugin.fetcher, "list_dataset_files", return_value=[]
            ) as ftp_list,
        ):
            self.plugin.datasus_list_datasets("sih-rd")
        get_ftp.assert_called()
        ftp_list.assert_called_once_with("ftp", "sih-rd")

    def test_unconfigured_uses_ftp(self):
        with (
            mock.patch.dict(os.environ, {}, clear=False),
            mock.patch.object(self.plugin, "_get_ftp", return_value="ftp"),
            mock.patch.object(
                self.plugin.fetcher, "list_dataset_files", return_value=[]
            ) as ftp_list,
        ):
            os.environ.pop(snapshot.ENV_DIR, None)
            self.plugin.datasus_list_datasets("sih-rd")
        ftp_list.assert_called_once()


class TestSnapshotNamesMatchLiveListing(SnapshotTestCase):
    """Local file names from the snapshot equal those from the live FTP listing."""

    # Four zips share one modification date; only the file name tells them apart.
    LISTING = [
        {
            "filename": f"{name}.zip",
            "full_path": f"/territorio/tabelas/2024/{name}.zip",
            "datetime": dt.datetime(2024, 7, 2, 13, 7),
            "extension": "zip",
            "size": 100 + i,
        }
        for i, name in enumerate(
            [
                "02-base_territorio_fev24",
                "03-base_territorio_mar24",
                "04-base_territorio_abr24",
                "05-base_territorio_mai24",
            ]
        )
    ]

    def test_base_territorial_names_are_unique_and_equal(self):
        from datasus_fetcher import fetcher, storage

        with mock.patch.object(
            fetcher, "_list_dir_for", side_effect=lambda *a, **kw: list(self.LISTING)
        ):
            live = fetcher.list_dataset_files(None, "base-territorial")
        records = [
            {
                "filename": f.filename,
                "full_path": f.full_path,
                "datetime": f.datetime.isoformat(),
                "extension": f.extension,
                "size": f.size,
                "dataset": f.dataset,
                # datasus-metadata writes the file-name suffix as ``subpartition``
                "partition": {
                    "uf": f.partition.uf,
                    "year": f.partition.year,
                    "month": f.partition.month,
                    "subpartition": f.partition.version,
                },
                "preliminary": f.preliminary,
            }
            for f in live
        ]
        self.write("data", "base-territorial", records)
        snap = snapshot.snapshot_data_files("base-territorial", base_dir=self.base)
        live_names = [storage.get_filename(f) for f in live]
        snap_names = [storage.get_filename(f) for f in snap]
        self.assertEqual(snap_names, live_names)
        self.assertEqual(len(set(snap_names)), 4)
        self.assertIn(
            "base-territorial_02-base_territorio_fev24@20240702.zip", snap_names
        )


if __name__ == "__main__":
    unittest.main()
