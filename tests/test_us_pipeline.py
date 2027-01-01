#!/usr/bin/env python3
"""
Phase 1 Data-Integrity & US Pipeline Unit Tests (stdlib unittest; runnable via unittest and pytest).

Covers:
  - Existing verify_us_financials.py against sample_us_extracted.json + sample_us_market.json
  - NYSE/NASDAQ 2025-2027 trading calendar (holidays & early-close cutoffs)
  - Drill A: Stale data (3 trading days old) -> fetch_us_market exits 2, quality.json status="stale",
             and verify_us_financials refuses to proceed with exit 2
  - Drill B: Schema drift (Close renamed to LastPrice) -> exits 2, zero column substitution
  - Drill C: Empty "[]" or HTML 502 payload -> exits 2, 0 retries
  - Drill D: Concurrent snapshot reuse under POSIX flock + dedup ledger blocking duplicate emits
  - EDGAR immutable raw snapshot SHA-256 archival
"""

from __future__ import annotations

import datetime as dt
import hashlib
import io
import json
import sys
import tempfile
import threading
import types
import unittest
import urllib.error
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = REPO_ROOT / ".agents" / "skills" / "us-stock-analysis" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import data_guard
import fetch_edgar
import fetch_us_market
import verify_us_financials


class _FakeILoc:
    def __init__(self, values):
        self._values = list(values)

    def __getitem__(self, idx):
        return self._values[idx]


class _FakeSeries:
    """Minimal pure-Python stand-in for pandas.Series."""

    def __init__(self, values, index):
        self._values = list(values)
        self.index = list(index)
        self.iloc = _FakeILoc(self._values)

    def dropna(self):
        pairs = [(i, v) for i, v in zip(self.index, self._values) if v is not None]
        return _FakeSeries([v for _, v in pairs], [i for i, _ in pairs])

    def __len__(self):
        return len(self._values)


class _FakeDataFrame:
    """Minimal pure-Python stand-in for pandas.DataFrame."""

    def __init__(self, data: dict, index: list):
        self._data = dict(data)
        self.columns = list(data.keys())
        self.index = list(index)
        self.empty = len(self.index) == 0 or len(self.columns) == 0

    def __getitem__(self, key):
        if key not in self._data:
            raise KeyError(key)
        return _FakeSeries(self._data[key], self.index)


class _FakeHTTPResponse:
    def __init__(self, body: bytes, status: int = 200, content_type: str = "text/plain"):
        self._body = body
        self.status = status
        self.headers = {"Content-Type": content_type}

    def read(self) -> bytes:
        return self._body

    def getcode(self) -> int:
        return self.status

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False


def _make_mock_yfinance(bars_by_ticker: dict, info_by_ticker: dict | None = None):
    info_map = info_by_ticker or {}

    class _FakeTicker:
        def __init__(self, symbol: str):
            self.symbol = symbol
            self.info = info_map.get(symbol, {
                "shortName": f"{symbol} Corp",
                "marketCap": 500_000_000_000,
                "enterpriseValue": 490_000_000_000,
                "beta": 1.1,
            })

        def history(self, period: str = "1y", auto_adjust: bool = True):
            return bars_by_ticker.get(self.symbol, _FakeDataFrame({}, []))

    mod = types.ModuleType("yfinance")
    mod.Ticker = _FakeTicker
    return mod


class TestUSPipelineAndDataIntegrity(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.tmp_path = Path(self.tmp.name)
        self.calendar_path = SCRIPTS_DIR / "calendars" / "nyse_nasdaq.csv"

    def tearDown(self):
        self.tmp.cleanup()

    def test_verify_us_financials_sample_fixtures(self):
        """Existing verify_us_financials.py passes on sample_us_extracted.json + sample_us_market.json."""
        out_file = self.tmp_path / "verified.json"
        rc = verify_us_financials.main([
            "--input", str(REPO_ROOT / "tests" / "sample_us_extracted.json"),
            "--market", str(REPO_ROOT / "tests" / "sample_us_market.json"),
            "--output", str(out_file),
        ])
        self.assertEqual(rc, 0)
        result = json.loads(out_file.read_text(encoding="utf-8"))
        self.assertEqual(result["identity_gate"]["overall_status"], "PASS")
        self.assertIsNotNone(result["valuation_and_reverse_dcf"])
        self.assertEqual(result["empirical_scores"]["piotroski_f_score"]["max_score"], 9)

    def test_nyse_nasdaq_calendar_holiday_and_early_close(self):
        """Calendar correctly handles 2026-07-03 observed holiday and 2026-11-27 13:00 ET early close."""
        # Friday 2026-07-03 is Independence Day Observed (closed) -> expected_as_of must be Thu 2026-07-02
        expected_hol, q_hol = data_guard.compute_expected_as_of(
            dt.datetime(2026, 7, 3, 21, 0, tzinfo=dt.timezone.utc),
            "NYSE",
            self.calendar_path,
        )
        self.assertEqual(expected_hol, "2026-07-02")
        self.assertEqual(q_hol, "exchange_calendar")

        # Friday 2026-11-27 (Day after Thanksgiving) closes at 13:00 ET (+30m buffer = 13:30 ET = 18:30 UTC in EST)
        expected_early, q_early = data_guard.compute_expected_as_of(
            dt.datetime(2026, 11, 27, 18, 45, tzinfo=dt.timezone.utc),
            "NYSE",
            self.calendar_path,
        )
        self.assertEqual(expected_early, "2026-11-27")
        self.assertEqual(q_early, "exchange_calendar")

    def test_fresh_market_fetch_passes_and_writes_manifest(self):
        """Happy path: fresh bar matching expected_as_of passes with exit 0 and writes manifest/quality."""
        # Monday 2026-06-15 22:00 UTC (18:00 EDT, after 16:30 ET cutoff) -> expected_as_of = 2026-06-15
        fred_csv = b"observation_date,DGS10\n2026-06-15,4.35\n"
        df = _FakeDataFrame({"Close": [248.0, 250.5]}, ["2026-06-12", "2026-06-15"])
        mock_yf = _make_mock_yfinance({"AAPL": df})

        out_dir = self.tmp_path / "fresh_out"
        market_out = out_dir / "market_context.json"
        raw_dir = self.tmp_path / "raw"

        with (
            mock.patch.dict(sys.modules, {"yfinance": mock_yf}),
            mock.patch("urllib.request.urlopen", return_value=_FakeHTTPResponse(fred_csv, 200, "text/csv")),
        ):
            rc = fetch_us_market.main([
                "--ticker", "AAPL",
                "--out", str(market_out),
                "--raw-dir", str(raw_dir),
                "--calendar", str(self.calendar_path),
                "--now-utc", "2026-06-15T22:00:00Z",
            ])

        self.assertEqual(rc, 0)
        payload = json.loads(market_out.read_text(encoding="utf-8"))
        self.assertEqual(payload["as_of"], "2026-06-15")
        self.assertEqual(payload["price_adjustment_basis"], "split_dividend_adjusted")
        self.assertEqual(payload["target"]["price_adjustment_basis"], "split_dividend_adjusted")

        quality = json.loads((out_dir / "quality.json").read_text(encoding="utf-8"))
        self.assertEqual(quality["freshness"]["status"], "fresh")
        self.assertTrue(quality["freshness"]["passed"])
        self.assertTrue((out_dir / "manifest.json").exists())

    def test_drill_a_stale_bar_blocks_fetch_and_verifier(self):
        """Drill A: Bar 3 trading days stale -> fetch_us_market exits 2, quality.json stale, verifier exits 2."""
        # Now is Thu 2026-06-18 22:00 UTC (expected_as_of = 2026-06-18), but bar is Mon 2026-06-15 (3 trading days stale)
        fred_csv = b"observation_date,DGS10\n2026-06-18,4.30\n"
        stale_df = _FakeDataFrame({"Close": [245.0, 247.0]}, ["2026-06-12", "2026-06-15"])
        mock_yf = _make_mock_yfinance({"AAPL": stale_df})

        out_dir = self.tmp_path / "drill_a"
        market_out = out_dir / "market_context.json"
        raw_dir = self.tmp_path / "raw_a"

        with (
            mock.patch.dict(sys.modules, {"yfinance": mock_yf}),
            mock.patch("urllib.request.urlopen", return_value=_FakeHTTPResponse(fred_csv, 200, "text/csv")),
        ):
            rc = fetch_us_market.main([
                "--ticker", "AAPL",
                "--out", str(market_out),
                "--raw-dir", str(raw_dir),
                "--calendar", str(self.calendar_path),
                "--now-utc", "2026-06-18T22:00:00Z",
            ])

        self.assertEqual(rc, data_guard.EXIT_DATA_GATE_BLOCKED)
        quality = json.loads((out_dir / "quality.json").read_text(encoding="utf-8"))
        self.assertEqual(quality["freshness"]["status"], "stale")
        self.assertFalse(quality["freshness"]["passed"])

        # Downstream verifier auto-discovers sibling manifest.json and refuses to proceed with exit 2
        verified_out = out_dir / "verified.json"
        rc_verify = verify_us_financials.main([
            "--input", str(REPO_ROOT / "tests" / "sample_us_extracted.json"),
            "--market", str(market_out),
            "--output", str(verified_out),
        ])
        self.assertEqual(rc_verify, data_guard.EXIT_DATA_GATE_BLOCKED)
        self.assertFalse(verified_out.exists())

        # With --allow-degraded, verifier is permitted to proceed
        rc_degraded = verify_us_financials.main([
            "--input", str(REPO_ROOT / "tests" / "sample_us_extracted.json"),
            "--market", str(market_out),
            "--output", str(verified_out),
            "--allow-degraded",
        ])
        self.assertEqual(rc_degraded, 0)
        self.assertTrue(verified_out.exists())

    def test_drill_b_missing_close_column_no_substitution(self):
        """Drill B: DataFrame with Close renamed to LastPrice -> exits 2, no column substitution."""
        fred_csv = b"observation_date,DGS10\n2026-06-15,4.30\n"
        drifted_df = _FakeDataFrame({"LastPrice": [248.0, 250.5]}, ["2026-06-12", "2026-06-15"])
        mock_yf = _make_mock_yfinance({"AAPL": drifted_df})

        out_dir = self.tmp_path / "drill_b"
        market_out = out_dir / "market_context.json"
        raw_dir = self.tmp_path / "raw_b"

        with (
            mock.patch.dict(sys.modules, {"yfinance": mock_yf}),
            mock.patch("urllib.request.urlopen", return_value=_FakeHTTPResponse(fred_csv, 200, "text/csv")),
        ):
            rc = fetch_us_market.main([
                "--ticker", "AAPL",
                "--out", str(market_out),
                "--raw-dir", str(raw_dir),
                "--calendar", str(self.calendar_path),
                "--now-utc", "2026-06-15T22:00:00Z",
            ])

        self.assertEqual(rc, data_guard.EXIT_DATA_GATE_BLOCKED)
        quality = json.loads((out_dir / "quality.json").read_text(encoding="utf-8"))
        schema_checks = [c for c in quality["checks"] if c["name"] == "target_price_schema"]
        self.assertEqual(len(schema_checks), 1)
        self.assertFalse(schema_checks[0]["passed"])
        self.assertIn("missing_required_column:Close", schema_checks[0]["detail"])

    def test_drill_c_empty_json_and_html_502_fail_fast_zero_retries(self):
        """Drill C: Empty '[]' or HTML 502 payload -> exits 2 with 0 retries (urlopen called once)."""
        fresh_df = _FakeDataFrame({"Close": [248.0, 250.5]}, ["2026-06-12", "2026-06-15"])
        # ^TNX intentionally empty so FRED failure cannot silently mask via ^TNX
        mock_yf = _make_mock_yfinance({"AAPL": fresh_df, "^TNX": _FakeDataFrame({}, [])})

        # Subcase 1: HTTP 200 returning empty JSON array "[]"
        out_dir_empty = self.tmp_path / "drill_c_empty"
        with (
            mock.patch.dict(sys.modules, {"yfinance": mock_yf}),
            mock.patch("urllib.request.urlopen", return_value=_FakeHTTPResponse(b"[]", 200, "application/json")) as mock_open,
        ):
            rc_empty = fetch_us_market.main([
                "--ticker", "AAPL",
                "--out", str(out_dir_empty / "market_context.json"),
                "--raw-dir", str(self.tmp_path / "raw_c_empty"),
                "--calendar", str(self.calendar_path),
                "--now-utc", "2026-06-15T22:00:00Z",
            ])
            self.assertEqual(rc_empty, data_guard.EXIT_DATA_GATE_BLOCKED)
            self.assertEqual(mock_open.call_count, 1, "Empty '[]' must fail fast with 0 retries")

        # Subcase 2: HTTP 502 returning HTML error page
        out_dir_html = self.tmp_path / "drill_c_html"
        html_err = urllib.error.HTTPError(
            url=fetch_us_market.FRED_DGS10_CSV_URL,
            code=502,
            msg="Bad Gateway",
            hdrs={"Content-Type": "text/html"},
            fp=io.BytesIO(b"<!DOCTYPE html><html><body>502 Bad Gateway</body></html>"),
        )
        with (
            mock.patch.dict(sys.modules, {"yfinance": mock_yf}),
            mock.patch("urllib.request.urlopen", side_effect=html_err) as mock_open_html,
        ):
            rc_html = fetch_us_market.main([
                "--ticker", "AAPL",
                "--out", str(out_dir_html / "market_context.json"),
                "--raw-dir", str(self.tmp_path / "raw_c_html"),
                "--calendar", str(self.calendar_path),
                "--now-utc", "2026-06-15T22:00:00Z",
            ])
            self.assertEqual(rc_html, data_guard.EXIT_DATA_GATE_BLOCKED)
            self.assertEqual(mock_open_html.call_count, 1, "HTML 502 must fail fast with 0 retries")

    def test_drill_d_concurrent_snapshot_reuse_and_dedup_ledger(self):
        """Drill D: Concurrent snapshot writers reuse immutable snapshot under lock; dedup blocks duplicate emit."""
        raw_dir = self.tmp_path / "raw_d"
        lock_path = raw_dir / "2026-06-15" / ".AAPL.lock"
        payload_bytes = b'{"ticker":"AAPL","price":250.5}\n'
        expected_sha = hashlib.sha256(payload_bytes).hexdigest()

        results = []
        barrier = threading.Barrier(2)

        def _worker(worker_id: int):
            barrier.wait()
            with data_guard.acquire_snapshot_lock(lock_path, timeout_sec=10.0):
                meta = data_guard.save_immutable_snapshot(
                    raw_dir=raw_dir,
                    as_of="2026-06-15",
                    source_name="yfinance_AAPL",
                    raw_bytes=payload_bytes,
                    http_status=200,
                    url="https://example.com/quote?api_key=TOPSECRET123",
                    headers={"Authorization": "Bearer secret-token"},
                    fetched_utc="2026-06-15T22:00:00Z",
                )
                results.append(meta)

        t1 = threading.Thread(target=_worker, args=(1,))
        t2 = threading.Thread(target=_worker, args=(2,))
        t1.start()
        t2.start()
        t1.join()
        t2.join()

        self.assertEqual(len(results), 2)
        self.assertEqual(results[0]["sha256"], expected_sha)
        self.assertEqual(results[1]["sha256"], expected_sha)
        self.assertEqual(sorted(bool(r["reused"]) for r in results), [False, True])
        # Verify secrets were redacted in meta.json
        self.assertNotIn("TOPSECRET123", results[0]["url"])
        self.assertEqual(results[0]["headers"]["Authorization"], "REDACTED")

        # Dedup ledger must allow first emit and block duplicate emit
        ledger_path = self.tmp_path / "dedup_ledger.json"
        first = data_guard.check_and_record_dedup(ledger_path, "us_market", "AAPL", "2026-06-15", "daily_report")
        second = data_guard.check_and_record_dedup(ledger_path, "us_market", "AAPL", "2026-06-15", "daily_report")
        self.assertTrue(first)
        self.assertFalse(second)

    def test_fetch_edgar_saves_immutable_snapshot_sha256(self):
        """fetch_edgar.py archives immutable raw snapshot + SHA-256 into data/raw/<as_of>/."""
        sample_facts = {
            "facts": {
                "us-gaap": {
                    "Revenues": {
                        "units": {
                            "USD": [
                                {
                                    "val": 100_000_000_000,
                                    "form": "10-K",
                                    "start": "2025-01-01",
                                    "end": "2025-12-31",
                                    "filed": "2026-02-14",
                                    "fy": 2025,
                                }
                            ]
                        }
                    },
                    "Assets": {
                        "units": {
                            "USD": [
                                {
                                    "val": 120_000_000_000,
                                    "form": "10-K",
                                    "end": "2025-12-31",
                                    "filed": "2026-02-14",
                                    "fy": 2025,
                                }
                            ]
                        }
                    },
                }
            }
        }

        class _FakeFilings:
            def latest(self, n):
                return None

            def head(self, n):
                return []

        class _FakeCompany:
            def __init__(self, ticker):
                self.cik = 320193
                self.name = "Apple Inc."

            def get_facts(self):
                return sample_facts

            def get_filings(self, form=""):
                return _FakeFilings()

        fake_edgar = types.ModuleType("edgar")
        fake_edgar.Company = _FakeCompany
        fake_edgar.set_identity = lambda ident: None

        out_dir = self.tmp_path / "edgar_out"
        raw_dir = self.tmp_path / "edgar_raw"
        with mock.patch.dict(sys.modules, {"edgar": fake_edgar}):
            rc = fetch_edgar.main([
                "--ticker", "AAPL",
                "--identity", "Test User test@example.com",
                "--years", "4",
                "--out-dir", str(out_dir),
                "--raw-dir", str(raw_dir),
            ])

        self.assertEqual(rc, 0)
        raw_snap = raw_dir / "2026-02-14" / "sec_edgar_AAPL.raw"
        meta_snap = raw_dir / "2026-02-14" / "sec_edgar_AAPL.meta.json"
        self.assertTrue(raw_snap.exists())
        self.assertTrue(meta_snap.exists())
        meta = json.loads(meta_snap.read_text(encoding="utf-8"))
        self.assertEqual(meta["sha256"], hashlib.sha256(raw_snap.read_bytes()).hexdigest())


if __name__ == "__main__":
    unittest.main()
