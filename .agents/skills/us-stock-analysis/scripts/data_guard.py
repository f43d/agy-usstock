#!/usr/bin/env python3
"""
data_guard.py — Pure-stdlib Phase 1 Operational Data-Integrity & Governance Core

Shared across f43d/agy-* repositories via f43d/antigravity-scaffold (REPLACE_SAFE).
Provides:
  - Venue-aware trading calendar evaluation & expected_as_of computation (DST/holiday/early-close)
  - 4-condition freshness gate (actual_as_of >= expected_as_of, core_refresh_ok, coverage, quality_errors == 0)
    plus premature-refresh detection and strict unknown != fresh enforcement (exit code 2)
  - Drill B (field drift / renamed columns / unit & leading-zero contracts) and Drill C (empty / HTML) fail-fast validators
  - Immutable raw snapshots (data/raw/<as_of>/<source>.raw + SHA-256 redacted *.meta.json)
  - Atomic manifest.json & quality.json writers + upstream manifest gate for downstream verifiers
  - POSIX fcntl.flock concurrency lock (Drill D) & alert/output deduplication ledger
  - Transient (429/5xx/timeout) vs non-retryable (400/401/403/404/schema/HTML) retry helper

Dependencies: Python 3.12 standard library only.
"""

from __future__ import annotations

import contextlib
import csv
import datetime as dt
import fcntl
import hashlib
import json
import os
import random
import re
import time
import urllib.error
import urllib.parse
from pathlib import Path
from typing import Any, Callable, Dict, Iterator, List, Optional, Sequence, Tuple, TypeVar
from zoneinfo import ZoneInfo

EXIT_OK = 0
EXIT_ERROR = 1
EXIT_DATA_GATE_BLOCKED = 2

T = TypeVar("T")

_SENSITIVE_PARAM_RE = re.compile(
    r"(?i)(api[_-]?key|token|secret|password|passwd|auth|cookie|session|sig|key)"
)
_SENSITIVE_HEADER_KEYS = {
    "authorization",
    "proxy-authorization",
    "cookie",
    "set-cookie",
    "x-api-key",
    "x-auth-token",
    "api-key",
}
_INLINE_SECRET_RE = re.compile(
    r"(?i)(api[_-]?key|token|secret|password|authorization|cookie)\s*[:=]\s*([^\s&;,\"'<>]+)"
)

# Venue schedule defaults: (IANA tz, default cutoff HH:MM local, early-close buffer minutes)
VENUE_SCHEDULES: Dict[str, Tuple[str, Tuple[int, int], int]] = {
    "NYSE": ("America/New_York", (16, 30), 30),
    "NASDAQ": ("America/New_York", (16, 30), 30),
    "HKEX": ("Asia/Hong_Kong", (16, 10), 10),
    "SSE": ("Asia/Shanghai", (15, 10), 10),
    "SZSE": ("Asia/Shanghai", (15, 10), 10),
    "BSE": ("Asia/Shanghai", (15, 10), 10),
    "LSE": ("Europe/London", (16, 40), 10),
    "COMEX": ("UTC", (22, 0), 0),
    "LBMA": ("UTC", (15, 30), 0),
    "SGE": ("UTC", (7, 30), 0),
    "CFTC": ("America/New_York", (15, 30), 0),
}


class TransientFetchError(RuntimeError):
    """Retryable upstream network / 429 / 5xx error."""


class NonRetryableFetchError(RuntimeError):
    """Fail-fast error: schema drift, stale data, HTML payload, 400/401/403/404."""


def _atomic_write_bytes(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = path.parent / f".{path.name}.{os.getpid()}.{time.time_ns()}.tmp"
    tmp_path.write_bytes(data)
    os.replace(tmp_path, path)


def _atomic_write_json(path: Path, obj: Any) -> None:
    payload = (json.dumps(obj, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    _atomic_write_bytes(path, payload)


def redact_secrets(text: str) -> str:
    """Scrub secret-looking key/value pairs from text before logging or writing error samples."""
    if not text:
        return text
    return _INLINE_SECRET_RE.sub(r"\1=REDACTED", text)


def redact_url(url: str) -> str:
    """Scrub sensitive query parameters (api_key, token, key, etc.) from URLs."""
    if not url:
        return url
    try:
        parts = urllib.parse.urlsplit(url)
        q_items = urllib.parse.parse_qsl(parts.query, keep_blank_values=True)
        redacted_q = [
            (k, "REDACTED" if _SENSITIVE_PARAM_RE.search(k) else v)
            for k, v in q_items
        ]
        new_query = urllib.parse.urlencode(redacted_q)
        return urllib.parse.urlunsplit((parts.scheme, parts.netloc, parts.path, new_query, ""))
    except Exception:
        return redact_secrets(url)


def redact_headers(headers: Optional[Dict[str, str]]) -> Dict[str, str]:
    """Return a copy of headers with Authorization, Cookie, and API keys redacted."""
    if not headers:
        return {}
    out: Dict[str, str] = {}
    for k, v in headers.items():
        if k.strip().lower() in _SENSITIVE_HEADER_KEYS or _SENSITIVE_PARAM_RE.search(k):
            out[k] = "REDACTED"
        else:
            out[k] = redact_secrets(str(v))
    return out


def _parse_hhmm(raw: str) -> Optional[Tuple[int, int]]:
    s = (raw or "").strip()
    if not s or ":" not in s:
        return None
    try:
        hh, mm = s.split(":", 1)
        return int(hh), int(mm)
    except ValueError:
        return None


def load_trading_calendar(
    calendar_path: Optional[Path],
) -> Tuple[Dict[str, Dict[str, Any]], str]:
    """Load an exchange trading calendar CSV (date,is_open[,early_close_et|half_day_hkt|cutoff_utc])."""
    if calendar_path is None or not Path(calendar_path).exists():
        return {}, "weekday_only"
    cal: Dict[str, Dict[str, Any]] = {}
    with Path(calendar_path).open("r", encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            d_str = (row.get("date") or "").strip()
            if len(d_str) != 10:
                continue
            is_open_raw = str(row.get("is_open") or "").strip().lower()
            is_open = is_open_raw in ("1", "true", "yes", "y", "open")
            early_raw = (
                row.get("early_close_et")
                or row.get("half_day_hkt")
                or row.get("early_close_local")
                or row.get("cutoff_utc")
                or ""
            ).strip()
            cal[d_str] = {
                "is_open": is_open,
                "early_close": _parse_hhmm(early_raw),
            }
    if not cal:
        return {}, "weekday_only"
    return cal, "exchange_calendar"


def compute_expected_as_of(
    now_utc: dt.datetime,
    venue: str = "NYSE",
    calendar_path: Optional[Path] = None,
) -> Tuple[str, str]:
    """Compute venue-aware expected_as_of (YYYY-MM-DD) and calendar_quality tag."""
    if now_utc.tzinfo is None:
        now_utc = now_utc.replace(tzinfo=dt.timezone.utc)

    venue_key = (venue or "NYSE").strip().upper()
    tz_name, default_cutoff, early_buf_min = VENUE_SCHEDULES.get(
        venue_key, ("UTC", (21, 0), 0)
    )
    local_tz = ZoneInfo(tz_name)
    now_local = now_utc.astimezone(local_tz)
    cal, cal_quality = load_trading_calendar(calendar_path)

    def _is_open(d: dt.date) -> bool:
        iso = d.isoformat()
        if iso in cal:
            return bool(cal[iso]["is_open"])
        return d.weekday() < 5

    def _cutoff_for(d: dt.date) -> dt.datetime:
        iso = d.isoformat()
        hh, mm = default_cutoff
        if iso in cal and cal[iso].get("early_close") is not None:
            e_hh, e_mm = cal[iso]["early_close"]
            base = dt.datetime(d.year, d.month, d.day, e_hh, e_mm, tzinfo=local_tz)
            return base + dt.timedelta(minutes=early_buf_min)
        return dt.datetime(d.year, d.month, d.day, hh, mm, tzinfo=local_tz)

    candidate = now_local.date()
    if _is_open(candidate) and now_local >= _cutoff_for(candidate):
        return candidate.isoformat(), cal_quality

    # Walk backward to the most recent open trading day
    for _ in range(15):
        candidate -= dt.timedelta(days=1)
        if _is_open(candidate):
            return candidate.isoformat(), cal_quality

    return candidate.isoformat(), cal_quality


def evaluate_freshness(
    actual_as_of: Optional[str],
    expected_as_of: Optional[str],
    core_refresh_ok: bool,
    required_field_coverage: float,
    min_coverage: float = 0.95,
    quality_errors: int = 0,
    duration_sec: Optional[float] = None,
    min_duration_sec: float = 0.0,
) -> Dict[str, Any]:
    """Enforce the 4-way freshness gate + premature-refresh detection. Unknown != fresh."""
    reasons: List[str] = []

    if not actual_as_of or not expected_as_of:
        reasons.append("undetermined_as_of_date")
        return {
            "status": "unknown",
            "passed": False,
            "exit_code": EXIT_DATA_GATE_BLOCKED,
            "actual_as_of": actual_as_of,
            "expected_as_of": expected_as_of,
            "core_refresh_ok": bool(core_refresh_ok),
            "required_field_coverage": round(float(required_field_coverage), 4),
            "min_coverage": float(min_coverage),
            "quality_errors": int(quality_errors),
            "duration_sec": duration_sec,
            "reasons": reasons,
        }

    if str(actual_as_of)[:10] < str(expected_as_of)[:10]:
        reasons.append(f"actual_as_of({str(actual_as_of)[:10]}) < expected_as_of({str(expected_as_of)[:10]})")
    if not core_refresh_ok:
        reasons.append("core_refresh_status!=success")
    if float(required_field_coverage) < float(min_coverage):
        reasons.append(
            f"required_field_coverage({required_field_coverage:.3f}) < min_coverage({min_coverage:.3f})"
        )
    if int(quality_errors) != 0:
        reasons.append(f"quality_errors({quality_errors}) != 0")
    if duration_sec is not None and min_duration_sec > 0.0 and float(duration_sec) < float(min_duration_sec):
        reasons.append(
            f"premature_refresh(duration={duration_sec:.2f}s < min={min_duration_sec:.2f}s)"
        )

    passed = len(reasons) == 0
    return {
        "status": "fresh" if passed else "stale",
        "passed": passed,
        "exit_code": EXIT_OK if passed else EXIT_DATA_GATE_BLOCKED,
        "actual_as_of": str(actual_as_of)[:10],
        "expected_as_of": str(expected_as_of)[:10],
        "core_refresh_ok": bool(core_refresh_ok),
        "required_field_coverage": round(float(required_field_coverage), 4),
        "min_coverage": float(min_coverage),
        "quality_errors": int(quality_errors),
        "duration_sec": duration_sec,
        "reasons": reasons,
    }


def validate_payload_and_schema(
    raw_bytes: bytes,
    content_type: str = "application/json",
    required_fields: Sequence[str] = (),
    forbidden_fallbacks: Sequence[str] = (),
    unit_contract: Optional[Dict[str, str]] = None,
    string_zero_padded_fields: Sequence[str] = (),
) -> Dict[str, Any]:
    """Drill B (field drift / unit / leading-zero) and Drill C (empty / HTML) fail-fast validator."""
    errors: List[str] = []
    if not raw_bytes or not raw_bytes.strip():
        return {
            "is_valid": False,
            "errors": ["empty_payload"],
            "error_sample": "",
            "parsed": None,
        }

    head = raw_bytes[:512].lstrip().lower()
    if (
        "text/html" in (content_type or "").lower()
        or head.startswith(b"<!doctype html")
        or head.startswith(b"<html")
        or b"<html" in head
    ):
        sample = redact_secrets(raw_bytes[:240].decode("utf-8", errors="replace"))
        return {
            "is_valid": False,
            "errors": ["html_payload_instead_of_data"],
            "error_sample": sample,
            "parsed": None,
        }

    try:
        parsed = json.loads(raw_bytes.decode("utf-8"))
    except Exception as exc:
        sample = redact_secrets(raw_bytes[:240].decode("utf-8", errors="replace"))
        return {
            "is_valid": False,
            "errors": [f"json_parse_error:{type(exc).__name__}"],
            "error_sample": sample,
            "parsed": None,
        }

    if parsed == [] or parsed == {}:
        return {
            "is_valid": False,
            "errors": ["empty_json_container"],
            "error_sample": json.dumps(parsed),
            "parsed": parsed,
        }

    sample_record: Optional[Dict[str, Any]] = None
    if isinstance(parsed, dict):
        sample_record = parsed
    elif isinstance(parsed, list) and parsed and isinstance(parsed[0], dict):
        sample_record = parsed[0]

    if sample_record is not None:
        missing = [f for f in required_fields if f not in sample_record or sample_record.get(f) is None]
        if missing:
            errors.append(f"missing_required_fields:{','.join(missing)}")

        for bad_col in forbidden_fallbacks:
            if bad_col in sample_record and any(f not in sample_record for f in required_fields):
                errors.append(f"forbidden_fallback_column_present:{bad_col}")

        if unit_contract:
            for field, expected_unit in unit_contract.items():
                actual_unit = sample_record.get(field)
                if actual_unit != expected_unit:
                    errors.append(
                        f"unit_contract_mismatch:{field}(actual={actual_unit!r},expected={expected_unit!r})"
                    )

        for zfield in string_zero_padded_fields:
            if zfield in sample_record and sample_record[zfield] is not None:
                val = sample_record[zfield]
                if not isinstance(val, str):
                    errors.append(f"non_string_zero_padded_field:{zfield}(type={type(val).__name__})")

    sample_str = None
    if errors:
        sample_str = redact_secrets(raw_bytes[:240].decode("utf-8", errors="replace"))

    return {
        "is_valid": len(errors) == 0,
        "errors": errors,
        "error_sample": sample_str,
        "parsed": parsed,
    }


def save_immutable_snapshot(
    raw_dir: Path,
    as_of: str,
    source_name: str,
    raw_bytes: bytes,
    http_status: int,
    url: str,
    headers: Optional[Dict[str, str]] = None,
    fetched_utc: Optional[str] = None,
) -> Dict[str, Any]:
    """Save immutable raw snapshot + redacted *.meta.json with SHA-256. Reuses existing snapshot if present."""
    safe_as_of = re.sub(r"[^0-9A-Za-z_-]", "_", str(as_of or "unknown"))
    safe_source = re.sub(r"[^0-9A-Za-z_.-]", "_", str(source_name))
    snap_dir = Path(raw_dir) / safe_as_of
    raw_path = snap_dir / f"{safe_source}.raw"
    meta_path = snap_dir / f"{safe_source}.meta.json"

    if raw_path.exists() and meta_path.exists() and raw_path.stat().st_size > 0:
        existing_bytes = raw_path.read_bytes()
        existing_sha = hashlib.sha256(existing_bytes).hexdigest()
        existing_meta = json.loads(meta_path.read_text(encoding="utf-8"))
        if existing_meta.get("sha256") == existing_sha:
            existing_meta["reused"] = True
            return existing_meta

    sha256 = hashlib.sha256(raw_bytes).hexdigest()
    ts_utc = fetched_utc or dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    meta = {
        "source_name": safe_source,
        "as_of": safe_as_of,
        "fetched_utc": ts_utc,
        "http_status": int(http_status),
        "url": redact_url(url),
        "headers": redact_headers(headers),
        "byte_size": len(raw_bytes),
        "sha256": sha256,
        "raw_path": str(raw_path),
        "reused": False,
    }
    _atomic_write_bytes(raw_path, raw_bytes)
    _atomic_write_json(meta_path, meta)
    return meta


def write_manifest_and_quality(
    out_dir: Path,
    as_of: str,
    input_artifacts: List[Dict[str, Any]],
    row_count: int,
    symbol_count: int,
    freshness: Dict[str, Any],
    quality_checks: List[Dict[str, Any]],
    calendar_quality: str,
    extra: Optional[Dict[str, Any]] = None,
) -> Tuple[Path, Path]:
    """Atomically write manifest.json and quality.json into out_dir."""
    out_path = Path(out_dir)
    now_utc = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    combined_hash = hashlib.sha256(
        "|".join(sorted(str(a.get("sha256", "")) for a in input_artifacts)).encode("utf-8")
    ).hexdigest()

    manifest: Dict[str, Any] = {
        "schema_version": "1.0.0",
        "generated_utc": now_utc,
        "as_of": as_of,
        "calendar_quality": calendar_quality,
        "input_sha256": combined_hash,
        "input_artifacts": input_artifacts,
        "row_count": int(row_count),
        "symbol_count": int(symbol_count),
        "freshness": freshness,
    }
    if extra:
        manifest["extra"] = extra

    quality: Dict[str, Any] = {
        "schema_version": "1.0.0",
        "generated_utc": now_utc,
        "as_of": as_of,
        "calendar_quality": calendar_quality,
        "freshness": freshness,
        "checks": quality_checks,
        "error_count": sum(1 for c in quality_checks if not c.get("passed", False)),
    }

    manifest_path = out_path / "manifest.json"
    quality_path = out_path / "quality.json"
    _atomic_write_json(manifest_path, manifest)
    _atomic_write_json(quality_path, quality)
    return manifest_path, quality_path


def verify_upstream_manifest(
    manifest_path: Path,
    allow_degraded: bool = False,
) -> Tuple[bool, Dict[str, Any]]:
    """Gate downstream verifiers on upstream manifest.json freshness."""
    p = Path(manifest_path)
    if not p.exists():
        return False, {"error": f"manifest_not_found:{p}"}
    try:
        manifest = json.loads(p.read_text(encoding="utf-8"))
    except Exception as exc:
        return False, {"error": f"manifest_parse_error:{type(exc).__name__}"}

    freshness = manifest.get("freshness") or {}
    if allow_degraded:
        return True, manifest
    ok = freshness.get("status") == "fresh" and freshness.get("passed") is True
    return ok, manifest


@contextlib.contextmanager
def acquire_snapshot_lock(lock_path: Path, timeout_sec: float = 30.0) -> Iterator[None]:
    """POSIX fcntl.flock exclusive lock for concurrent snapshot reuse (Drill D)."""
    lp = Path(lock_path)
    lp.parent.mkdir(parents=True, exist_ok=True)
    deadline = time.monotonic() + float(timeout_sec)
    fh = lp.open("a+", encoding="utf-8")
    try:
        while True:
            try:
                fcntl.flock(fh.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except BlockingIOError:
                if time.monotonic() >= deadline:
                    raise TimeoutError(f"Timed out waiting for snapshot lock: {lp}")
                time.sleep(0.05)
        yield
    finally:
        try:
            fcntl.flock(fh.fileno(), fcntl.LOCK_UN)
        finally:
            fh.close()


def check_and_record_dedup(
    ledger_path: Path,
    channel: str,
    task: str,
    as_of: str,
    message_type: str,
) -> bool:
    """Return True and record key if not yet emitted; return False if duplicate."""
    lp = Path(ledger_path)
    lock_path = lp.with_suffix(lp.suffix + ".lock")
    dedup_key = f"{channel}|{task}|{as_of}|{message_type}"
    with acquire_snapshot_lock(lock_path, timeout_sec=15.0):
        ledger: Dict[str, str] = {}
        if lp.exists():
            try:
                loaded = json.loads(lp.read_text(encoding="utf-8"))
                if isinstance(loaded, dict):
                    ledger = loaded
            except Exception:
                ledger = {}
        if dedup_key in ledger:
            return False
        ledger[dedup_key] = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        _atomic_write_json(lp, ledger)
        return True


def _is_transient_error(exc: Exception) -> bool:
    if isinstance(exc, NonRetryableFetchError):
        return False
    if isinstance(exc, (TransientFetchError, TimeoutError, ConnectionError)):
        return True
    if isinstance(exc, urllib.error.HTTPError):
        return exc.code == 429 or exc.code >= 500
    # Support requests.HTTPError without importing requests
    resp = getattr(exc, "response", None)
    status_code = getattr(resp, "status_code", None)
    if isinstance(status_code, int):
        return status_code == 429 or status_code >= 500
    return False


def fetch_with_retry(
    fetch_fn: Callable[[], T],
    max_retries: int = 3,
    base_delay_sec: float = 0.5,
    sleep_fn: Callable[[float], None] = time.sleep,
) -> T:
    """Retry transient network/429/5xx faults with exponential backoff + jitter; fail fast otherwise."""
    attempt = 0
    while True:
        try:
            return fetch_fn()
        except Exception as exc:
            if not _is_transient_error(exc) or attempt >= max_retries:
                raise
            delay = base_delay_sec * (2 ** attempt) + random.uniform(0.0, 0.25 * base_delay_sec)
            sleep_fn(delay)
            attempt += 1
