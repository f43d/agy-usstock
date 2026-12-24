#!/usr/bin/env python3
"""Unit tests for scripts/sync_gdrive.py (stdlib unittest + unittest.mock only)."""

from __future__ import annotations

import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPT_PATH = REPO_ROOT / ".agents" / "skills" / "us-stock-analysis" / "scripts" / "sync_gdrive.py"

spec = importlib.util.spec_from_file_location("sync_gdrive", SCRIPT_PATH)
sync_gdrive = importlib.util.module_from_spec(spec)
assert spec and spec.loader
spec.loader.exec_module(sync_gdrive)


class TestSyncGDriveHelpers(unittest.TestCase):
    def test_normalize_ticker(self) -> None:
        self.assertEqual(sync_gdrive.normalize_ticker(" orcl "), "ORCL")
        self.assertEqual(sync_gdrive.normalize_ticker("aapl"), "AAPL")
        with self.assertRaises(ValueError):
            sync_gdrive.normalize_ticker("   ")

    def test_period_detection_and_deliverable_collection(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp) / "output"
            out_dir.mkdir()
            files = [
                "ORCL_2026全年_us_zh_report.pdf",
                "ORCL_2026全年_us_zh_report.html",
                "ORCL_甲骨文公司_2026全年_持有觀察_64分.md",
                "AAPL_蘋果公司_2026全年_持有觀察_88分.md",
                "ORCL_2026全年_scratch.txt",
            ]
            for f in files:
                (out_dir / f).write_text("dummy", encoding="utf-8")

            detected = sync_gdrive.detect_latest_period("orcl", out_dir)
            self.assertEqual(detected, "FY2026")

            collected = sync_gdrive.collect_deliverables("orcl", out_dir, period=detected)
            self.assertEqual(
                [p.name for p in collected],
                sorted([
                    "ORCL_2026全年_us_zh_report.pdf",
                    "ORCL_2026全年_us_zh_report.html",
                    "ORCL_甲骨文公司_2026全年_持有觀察_64分.md",
                ]),
            )


class TestSyncGDriveGracefulAndStrict(unittest.TestCase):
    @mock.patch.object(sync_gdrive.shutil, "which", return_value=None)
    def test_missing_binary_graceful_exits_zero(self, _mock_which: mock.Mock) -> None:
        rc = sync_gdrive.main(["--status"])
        self.assertEqual(rc, 0)

    @mock.patch.object(sync_gdrive.shutil, "which", return_value=None)
    def test_missing_binary_strict_exits_nonzero(self, _mock_which: mock.Mock) -> None:
        rc = sync_gdrive.main(["--status", "--strict"])
        self.assertEqual(rc, 1)

    @mock.patch.object(sync_gdrive.shutil, "which", return_value="/usr/local/bin/gdrive")
    @mock.patch.object(sync_gdrive.subprocess, "run")
    def test_unauthenticated_graceful_vs_strict(self, mock_run: mock.Mock, _mock_which: mock.Mock) -> None:
        mock_run.return_value = mock.Mock(returncode=1, stdout="", stderr="not authenticated")
        self.assertEqual(sync_gdrive.main(["--push", "ORCL"]), 0)
        self.assertEqual(sync_gdrive.main(["--push", "ORCL", "--strict"]), 1)


class TestSyncGDriveIdempotency(unittest.TestCase):
    def test_upload_or_update_idempotent(self) -> None:
        client = sync_gdrive.GDriveClient()
        with tempfile.TemporaryDirectory() as tmp:
            existing_file = Path(tmp) / "ORCL_2026全年_us_zh_report.pdf"
            new_file = Path(tmp) / "ORCL_2026全年_us_zh_report.html"
            existing_file.write_bytes(b"%PDF-1.4")
            new_file.write_text("<html></html>", encoding="utf-8")

            existing_map = {"ORCL_2026全年_us_zh_report.pdf": "file_id_123"}
            with mock.patch.object(client, "_run", return_value="ok") as mock_run:
                act1 = client.upload_or_update(existing_file, "folder_fy26", existing_by_name=existing_map)
                act2 = client.upload_or_update(new_file, "folder_fy26", existing_by_name=existing_map)

                self.assertEqual(act1, "updated")
                self.assertEqual(act2, "uploaded")
                self.assertEqual(
                    mock_run.call_args_list[0].args[0],
                    ["mutate", "update", "file_id_123", str(existing_file)],
                )
                self.assertEqual(
                    mock_run.call_args_list[1].args[0],
                    ["mutate", "upload", "--parent", "folder_fy26", str(new_file)],
                )

    def test_pull_skips_existing_unless_force(self) -> None:
        client = sync_gdrive.GDriveClient()
        with tempfile.TemporaryDirectory() as tmp:
            repo_root = Path(tmp)
            out_dir = repo_root / "output"
            out_dir.mkdir()
            local_pdf = out_dir / "ORCL_2026全年_us_zh_report.pdf"
            local_pdf.write_bytes(b"existing")

            with (
                mock.patch.object(client, "check_auth", return_value=(True, "ok")),
                mock.patch.object(client, "find_folder", return_value={"id": "orcl_dir", "name": "ORCL"}),
                mock.patch.object(
                    client,
                    "list_children",
                    side_effect=[
                        [{"id": "fy26_dir", "name": "FY2026", "mimeType": "application/vnd.google-apps.folder"}],
                        [{"id": "pdf_id", "name": "ORCL_2026全年_us_zh_report.pdf", "mimeType": "application/pdf"}],
                    ],
                ),
                mock.patch.object(client, "download_file") as mock_dl,
            ):
                rc = sync_gdrive.cmd_pull(
                    client,
                    ticker="orcl",
                    repo_root=repo_root,
                    root_name="US-Stocks",
                    root_id="root_id",
                    period="FY2026",
                    include_raw_cache=False,
                    force=False,
                    graceful=False,
                )
                self.assertEqual(rc, 0)
                mock_dl.assert_not_called()

            # Now test with force=True
            with (
                mock.patch.object(client, "check_auth", return_value=(True, "ok")),
                mock.patch.object(client, "find_folder", return_value={"id": "orcl_dir", "name": "ORCL"}),
                mock.patch.object(
                    client,
                    "list_children",
                    side_effect=[
                        [{"id": "fy26_dir", "name": "FY2026", "mimeType": "application/vnd.google-apps.folder"}],
                        [{"id": "pdf_id", "name": "ORCL_2026全年_us_zh_report.pdf", "mimeType": "application/pdf"}],
                    ],
                ),
                mock.patch.object(client, "download_file") as mock_dl_force,
            ):
                rc = sync_gdrive.cmd_pull(
                    client,
                    ticker="orcl",
                    repo_root=repo_root,
                    root_name="US-Stocks",
                    root_id="root_id",
                    period="FY2026",
                    include_raw_cache=False,
                    force=True,
                    graceful=False,
                )
                self.assertEqual(rc, 0)
                mock_dl_force.assert_called_once_with("pdf_id", local_pdf)


if __name__ == "__main__":
    unittest.main()
