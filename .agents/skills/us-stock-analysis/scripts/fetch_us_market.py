#!/usr/bin/env python3
"""
US Market Data, Peer Multiples & 10Y Treasury Risk-Free Rate Fetcher ($0 cost)
10Y Treasury fallback cascade:
  1. FRED public CSV (DGS10, no API key)
  2. Optional FRED API JSON (if FRED_API_KEY env var is set)
  3. Live Yahoo Finance ^TNX (Close / 10 for %, / 1000 for decimal)
  4. Hardcoded 4.25% fallback only if all live sources fail (blocked unless --allow-degraded)

Usage:
  uv run --python 3.12 --with yfinance python3 scripts/fetch_us_market.py \
      --ticker AAPL --peers MSFT,GOOGL,AMZN,META
"""

import argparse
import csv
import io
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

_SCRIPT_DIR = Path(__file__).resolve().parent
if str(_SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPT_DIR))

import data_guard

FRED_DGS10_CSV_URL = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=DGS10"
FRED_DGS10_API_URL = "https://api.stlouisfed.org/fred/series/observations"
DEFAULT_CALENDAR_PATH = _SCRIPT_DIR / "calendars" / "nyse_nasdaq.csv"
PRICE_ADJUSTMENT_BASIS = "split_dividend_adjusted"


def _safe_float(val: Any) -> Optional[float]:
    try:
        if val is None:
            return None
        f = float(val)
        return None if f != f else f
    except (TypeError, ValueError):
        return None


def _parse_now_utc(raw: Optional[str]) -> datetime:
    if not raw:
        return datetime.now(timezone.utc)
    s = raw.strip()
    if s.endswith("Z"):
        s = s[:-1] + "+00:00"
    parsed = datetime.fromisoformat(s)
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def _http_get_with_retry(
    url: str,
    headers: Optional[Dict[str, str]] = None,
    expect_json: bool = False,
    timeout: int = 10,
) -> Tuple[bytes, int, str]:
    """Fetch URL with data_guard.fetch_with_retry and fail fast on empty/HTML payloads (Drill C)."""
    req_headers = headers or {"User-Agent": "agy-usstock/1.1"}

    def _do_fetch() -> Tuple[bytes, int, str]:
        req = urllib.request.Request(url, headers=req_headers)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                raw_bytes = resp.read()
                status = getattr(resp, "status", None)
                if status is None and hasattr(resp, "getcode"):
                    status = resp.getcode()
                status = int(status or 200)
                ctype = ""
                if hasattr(resp, "headers") and resp.headers is not None:
                    ctype = resp.headers.get("Content-Type", "") or ""
        except urllib.error.HTTPError as exc:
            body = b""
            try:
                body = exc.read() or b""
            except Exception:
                pass
            ctype = ""
            if getattr(exc, "headers", None) is not None:
                ctype = exc.headers.get("Content-Type", "") or ""
            head = body[:512].lstrip().lower()
            if (
                "text/html" in ctype.lower()
                or head.startswith(b"<!doctype html")
                or head.startswith(b"<html")
                or b"<html" in head
            ):
                raise data_guard.NonRetryableFetchError(
                    f"html_payload_instead_of_data:http_{exc.code}"
                ) from exc
            raise

        if not raw_bytes or not raw_bytes.strip():
            raise data_guard.NonRetryableFetchError("empty_payload")

        head = raw_bytes[:512].lstrip().lower()
        if (
            expect_json
            or "text/html" in ctype.lower()
            or head.startswith((b"<!doctype html", b"<html", b"[", b"{"))
            or b"<html" in head
        ):
            check = data_guard.validate_payload_and_schema(
                raw_bytes,
                content_type=ctype or ("application/json" if expect_json else "text/plain"),
                required_fields=("observations",) if expect_json else (),
            )
            if not check["is_valid"]:
                raise data_guard.NonRetryableFetchError(",".join(check["errors"]))
            if not expect_json and raw_bytes.strip() in (b"[]", b"{}"):
                raise data_guard.NonRetryableFetchError("empty_json_container")

        return raw_bytes, status, ctype

    return data_guard.fetch_with_retry(_do_fetch)


def fetch_10y_treasury_yield(
    yf_mod: Any = None,
    raw_captures: Optional[List[Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """
    Fetch latest US 10-Year Treasury Yield with 4-tier cascade:
      1. FRED DGS10 public CSV
      2. FRED API (optional FRED_API_KEY env var)
      3. Live Yahoo Finance ^TNX (divided by 10)
      4. Hardcoded 4.25% fallback
    """
    errors: List[str] = []
    non_retryable_errors: List[str] = []

    # Tier 1: FRED public CSV (no API key)
    try:
        req_headers = {"User-Agent": "agy-usstock/1.1"}
        raw_bytes, status, ctype = _http_get_with_retry(
            FRED_DGS10_CSV_URL, headers=req_headers, expect_json=False, timeout=10
        )
        if raw_captures is not None:
            raw_captures.append({
                "source_name": "fred_dgs10_csv",
                "raw_bytes": raw_bytes,
                "http_status": status,
                "url": FRED_DGS10_CSV_URL,
                "headers": req_headers,
            })
        text = raw_bytes.decode("utf-8")
        reader = csv.DictReader(io.StringIO(text))
        latest_date, latest_val = None, None
        for row in reader:
            val_str = (row.get("DGS10") or "").strip()
            if val_str and val_str != ".":
                latest_date = row.get("observation_date") or row.get("DATE")
                latest_val = float(val_str) / 100.0
        if latest_val is not None:
            return {
                "risk_free_rate": round(latest_val, 5),
                "risk_free_rate_pct": round(latest_val * 100.0, 2),
                "as_of_date": latest_date,
                "source": "FRED DGS10 CSV (10Y US Treasury)",
                "is_fallback": False,
            }
        errors.append("FRED CSV empty")
    except data_guard.NonRetryableFetchError as exc:
        msg = data_guard.redact_secrets(str(exc))
        errors.append(f"FRED CSV: {msg}")
        non_retryable_errors.append(f"fred_csv:{msg}")
    except Exception as exc:
        errors.append(f"FRED CSV: {data_guard.redact_secrets(str(exc))}")

    # Tier 2: Optional FRED_API_KEY JSON endpoint
    fred_api_key = os.environ.get("FRED_API_KEY", "").strip()
    if fred_api_key:
        try:
            params = urllib.parse.urlencode({
                "series_id": "DGS10",
                "api_key": fred_api_key,
                "file_type": "json",
                "sort_order": "desc",
                "limit": 10,
            })
            api_url = f"{FRED_DGS10_API_URL}?{params}"
            req_headers = {"User-Agent": "agy-usstock/1.1"}
            raw_bytes, status, ctype = _http_get_with_retry(
                api_url, headers=req_headers, expect_json=True, timeout=10
            )
            if raw_captures is not None:
                raw_captures.append({
                    "source_name": "fred_dgs10_api",
                    "raw_bytes": raw_bytes,
                    "http_status": status,
                    "url": api_url,
                    "headers": req_headers,
                })
            data = json.loads(raw_bytes.decode("utf-8"))
            for obs in data.get("observations", []):
                val_str = (obs.get("value") or "").strip()
                if val_str and val_str != ".":
                    latest_val = float(val_str) / 100.0
                    return {
                        "risk_free_rate": round(latest_val, 5),
                        "risk_free_rate_pct": round(latest_val * 100.0, 2),
                        "as_of_date": obs.get("date"),
                        "source": "FRED DGS10 API (10Y US Treasury)",
                        "is_fallback": False,
                    }
            errors.append("FRED API empty")
        except data_guard.NonRetryableFetchError as exc:
            msg = data_guard.redact_secrets(str(exc))
            errors.append(f"FRED API: {msg}")
            non_retryable_errors.append(f"fred_api:{msg}")
        except Exception as exc:
            errors.append(f"FRED API: {data_guard.redact_secrets(str(exc))}")

    # Tier 3: Live Yahoo Finance ^TNX (CBOE 10-Year Treasury Yield Index = yield% * 10)
    if yf_mod is not None:
        try:
            tnx = yf_mod.Ticker("^TNX")
            hist = tnx.history(period="5d")
            if hist is not None and not hist.empty:
                if hasattr(hist, "columns") and "Close" not in hist.columns:
                    raise data_guard.NonRetryableFetchError("missing_required_column:Close(^TNX)")
                closes = hist["Close"].dropna()
                if len(closes) > 0:
                    tnx_val = float(closes.iloc[-1])
                    yield_pct = tnx_val / 10.0 if tnx_val > 20.0 else tnx_val
                    yield_dec = yield_pct / 100.0
                    bar_date = str(closes.index[-1])[:10]
                    return {
                        "risk_free_rate": round(yield_dec, 5),
                        "risk_free_rate_pct": round(yield_pct, 2),
                        "as_of_date": bar_date,
                        "source": "Yahoo Finance ^TNX (live 10Y US Treasury fallback)",
                        "is_fallback": False,
                    }
            errors.append("Yahoo ^TNX empty")
        except data_guard.NonRetryableFetchError as exc:
            msg = data_guard.redact_secrets(str(exc))
            errors.append(f"Yahoo ^TNX: {msg}")
            non_retryable_errors.append(f"tnx:{msg}")
        except Exception as exc:
            errors.append(f"Yahoo ^TNX: {data_guard.redact_secrets(str(exc))}")

    # Tier 4: Last-resort static fallback
    return {
        "risk_free_rate": 0.0425,
        "risk_free_rate_pct": 4.25,
        "as_of_date": None,
        "source": f"Fallback 4.25% (all live sources failed: {'; '.join(errors)})",
        "is_fallback": True,
        "errors": errors,
        "non_retryable_errors": non_retryable_errors,
    }


def _extract_stmt_ttm_or_latest(
    t: Any,
    quarterly_attr: str,
    annual_attr: str,
    row_candidates: List[str],
) -> Optional[float]:
    """Extract TTM sum (last 4 quarters) or latest annual figure from a yfinance DataFrame."""
    try:
        qdf = getattr(t, quarterly_attr, None)
        if qdf is not None and not qdf.empty:
            for label in row_candidates:
                if label in qdf.index:
                    vals = qdf.loc[label].dropna()
                    if len(vals) >= 4:
                        return float(vals.iloc[:4].sum())
    except Exception:
        pass

    try:
        adf = getattr(t, annual_attr, None)
        if adf is not None and not adf.empty:
            for label in row_candidates:
                if label in adf.index:
                    vals = adf.loc[label].dropna()
                    if len(vals) >= 1:
                        return float(vals.iloc[0])
    except Exception:
        pass

    return None


def fetch_ticker_snapshot(yf_mod: Any, symbol: str) -> Dict[str, Any]:
    t = yf_mod.Ticker(symbol)
    info = t.info or {}
    try:
        hist = t.history(period="1y", auto_adjust=True)
    except TypeError:
        hist = t.history(period="1y")

    ret_1m = ret_3m = ret_6m = ret_1y = None
    bar_as_of: Optional[str] = None
    bar_count = 0
    last_close = _safe_float(info.get("currentPrice") or info.get("regularMarketPrice"))

    if hist is not None and not hist.empty:
        # Drill B: strictly require 'Close' column; never silently substitute another column
        cols = getattr(hist, "columns", None)
        if cols is not None and "Close" not in cols:
            raise data_guard.NonRetryableFetchError(
                f"missing_required_column:Close(symbol={symbol},columns={list(cols)})"
            )
        try:
            close_series = hist["Close"]
        except KeyError as exc:
            raise data_guard.NonRetryableFetchError(
                f"missing_required_column:Close(symbol={symbol})"
            ) from exc

        closes = close_series.dropna()
        bar_count = len(closes)
        if bar_count > 0:
            last_close = float(closes.iloc[-1])
            bar_as_of = str(closes.index[-1])[:10]
            if bar_count >= 22:
                ret_1m = round((closes.iloc[-1] / closes.iloc[-22] - 1.0) * 100.0, 2)
            if bar_count >= 64:
                ret_3m = round((closes.iloc[-1] / closes.iloc[-64] - 1.0) * 100.0, 2)
            if bar_count >= 127:
                ret_6m = round((closes.iloc[-1] / closes.iloc[-127] - 1.0) * 100.0, 2)
            ret_1y = round((closes.iloc[-1] / closes.iloc[0] - 1.0) * 100.0, 2)

    mcap = _safe_float(info.get("marketCap"))
    ev = _safe_float(info.get("enterpriseValue"))

    # Extract TTM / latest annual EBIT for peer EV/EBIT
    ebit = _extract_stmt_ttm_or_latest(
        t,
        "quarterly_income_stmt",
        "income_stmt",
        ["Operating Income", "EBIT", "Total Operating Income As Reported"],
    )
    if ebit is None:
        op_margin = _safe_float(info.get("operatingMargins"))
        total_rev = _safe_float(info.get("totalRevenue"))
        if op_margin is not None and total_rev is not None:
            ebit = op_margin * total_rev

    # Extract TTM / latest annual Free Cash Flow for peer FCF Yield
    fcf = _safe_float(info.get("freeCashflow"))
    if fcf is None:
        fcf = _extract_stmt_ttm_or_latest(
            t, "quarterly_cashflow", "cashflow", ["Free Cash Flow"]
        )
    if fcf is None:
        ocf = _extract_stmt_ttm_or_latest(
            t, "quarterly_cashflow", "cashflow", ["Operating Cash Flow", "Total Cash From Operating Activities"]
        )
        capex = _extract_stmt_ttm_or_latest(
            t, "quarterly_cashflow", "cashflow", ["Capital Expenditure", "Capital Expenditures"]
        )
        if ocf is not None and capex is not None:
            fcf = ocf - abs(capex)

    ev_to_ebit = round(ev / ebit, 2) if (ev is not None and ebit is not None and ebit > 0) else None
    fcf_yield_pct = round((fcf / mcap) * 100.0, 2) if (fcf is not None and mcap is not None and mcap > 0) else None

    return {
        "ticker": symbol,
        "short_name": info.get("shortName") or symbol,
        "sector": info.get("sector"),
        "industry": info.get("industry"),
        "as_of": bar_as_of,
        "bar_count": bar_count,
        "price_adjustment_basis": PRICE_ADJUSTMENT_BASIS,
        "price": round(last_close, 2) if last_close is not None else None,
        "market_cap": mcap,
        "enterprise_value": ev,
        "ebit_ttm": ebit,
        "free_cash_flow_ttm": fcf,
        "beta": _safe_float(info.get("beta")),
        "fifty_two_week_high": _safe_float(info.get("fiftyTwoWeekHigh")),
        "fifty_two_week_low": _safe_float(info.get("fiftyTwoWeekLow")),
        "trailing_pe": _safe_float(info.get("trailingPE")),
        "forward_pe": _safe_float(info.get("forwardPE")),
        "ev_to_ebit": ev_to_ebit,
        "ev_to_ebitda": _safe_float(info.get("enterpriseToEbitda")),
        "ev_to_revenue": _safe_float(info.get("enterpriseToRevenue")),
        "price_to_book": _safe_float(info.get("priceToBook")),
        "fcf_yield_pct": fcf_yield_pct,
        "operating_margin_pct": round(info["operatingMargins"] * 100.0, 2) if _safe_float(info.get("operatingMargins")) is not None else None,
        "revenue_growth_pct": round(info["revenueGrowth"] * 100.0, 2) if _safe_float(info.get("revenueGrowth")) is not None else None,
        "dividend_yield_pct": round(info["dividendYield"] * 100.0, 2) if _safe_float(info.get("dividendYield")) is not None else None,
        "trailing_returns_pct": {
            "1m": ret_1m,
            "3m": ret_3m,
            "6m": ret_6m,
            "1y": ret_1y,
        },
    }


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Fetch US market snapshot, peer multiples, and 10Y Treasury yield")
    parser.add_argument("--ticker", required=True, help="Target US ticker (e.g., AAPL)")
    parser.add_argument("--peers", default="", help="Comma-separated peer tickers (e.g., MSFT,GOOGL,AMZN,META)")
    parser.add_argument("--out", default=None, help="Output JSON path (default: workspace/<TICKER>/market_context.json)")
    parser.add_argument("--allow-degraded", action="store_true", help="Allow degraded/stale output without blocking exit code")
    parser.add_argument("--raw-dir", default="data/raw", help="Immutable raw snapshot directory (default: data/raw)")
    parser.add_argument("--calendar", default=str(DEFAULT_CALENDAR_PATH), help="Path to NYSE/NASDAQ trading calendar CSV")
    parser.add_argument("--now-utc", default=None, help="Optional ISO-8601 UTC timestamp for deterministic testing")
    args = parser.parse_args(argv)

    try:
        import yfinance as yf
    except ImportError:
        print("ERROR: yfinance not installed. Run with: uv run --python 3.12 --with yfinance python3 scripts/fetch_us_market.py ...", file=sys.stderr)
        return 1

    ticker = args.ticker.upper().strip()
    peer_list = [p.strip().upper() for p in args.peers.split(",") if p.strip() and p.strip().upper() != ticker]

    now_utc = _parse_now_utc(args.now_utc)
    fetched_utc_str = now_utc.strftime("%Y-%m-%dT%H:%M:%SZ")
    calendar_path = Path(args.calendar) if args.calendar else None
    expected_as_of, calendar_quality = data_guard.compute_expected_as_of(now_utc, "NYSE", calendar_path)

    out_path = Path(args.out) if args.out else Path("workspace") / ticker / "market_context.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    raw_dir = Path(args.raw_dir)

    raw_captures: List[Dict[str, Any]] = []
    quality_checks: List[Dict[str, Any]] = []
    core_refresh_ok = True

    macro = fetch_10y_treasury_yield(yf, raw_captures=raw_captures)
    macro_fallback = bool(macro.get("is_fallback"))
    if macro_fallback:
        core_refresh_ok = False
        quality_checks.append({
            "name": "treasury_10y_live_source",
            "passed": False,
            "detail": data_guard.redact_secrets(str(macro.get("source", "fallback_4.25%"))),
        })
    else:
        quality_checks.append({
            "name": "treasury_10y_live_source",
            "passed": True,
            "detail": str(macro.get("source")),
        })

    target: Optional[Dict[str, Any]] = None
    peers: List[Dict[str, Any]] = []
    target_schema_error: Optional[str] = None

    try:
        target = fetch_ticker_snapshot(yf, ticker)
        quality_checks.append({
            "name": "target_price_schema",
            "passed": True,
            "detail": f"Close column present; price_adjustment_basis={target['price_adjustment_basis']}",
        })
    except data_guard.NonRetryableFetchError as exc:
        core_refresh_ok = False
        target_schema_error = data_guard.redact_secrets(str(exc))
        quality_checks.append({
            "name": "target_price_schema",
            "passed": False,
            "detail": target_schema_error,
        })
    except Exception as exc:
        core_refresh_ok = False
        target_schema_error = data_guard.redact_secrets(str(exc))
        quality_checks.append({
            "name": "target_price_schema",
            "passed": False,
            "detail": target_schema_error,
        })

    if target is not None:
        for p in peer_list:
            try:
                peers.append(fetch_ticker_snapshot(yf, p))
            except data_guard.NonRetryableFetchError as exc:
                quality_checks.append({
                    "name": f"peer_price_schema_{p}",
                    "passed": False,
                    "detail": data_guard.redact_secrets(str(exc)),
                })

    actual_as_of = target.get("as_of") if target else None
    snapshot_as_of = actual_as_of or expected_as_of

    required_target_fields = ("ticker", "price", "as_of", "price_adjustment_basis")
    if target is not None:
        present = sum(1 for k in required_target_fields if target.get(k) is not None)
        required_field_coverage = present / len(required_target_fields)
    else:
        required_field_coverage = 0.0

    quality_checks.append({
        "name": "target_required_fields",
        "passed": required_field_coverage >= 0.95,
        "detail": f"coverage={required_field_coverage:.2f}",
    })

    quality_errors = sum(1 for c in quality_checks if not c.get("passed", False))
    freshness = data_guard.evaluate_freshness(
        actual_as_of=actual_as_of,
        expected_as_of=expected_as_of,
        core_refresh_ok=core_refresh_ok,
        required_field_coverage=required_field_coverage,
        min_coverage=0.95,
        quality_errors=quality_errors,
    )

    quality_checks.append({
        "name": "freshness_gate",
        "passed": bool(freshness["passed"]),
        "detail": "; ".join(freshness.get("reasons") or ["fresh"]),
    })

    payload = {
        "fetched_utc": fetched_utc_str,
        "as_of": actual_as_of,
        "expected_as_of": expected_as_of,
        "price_adjustment_basis": PRICE_ADJUSTMENT_BASIS,
        "macro": macro,
        "target": target or {"ticker": ticker, "error": target_schema_error},
        "peers": peers,
    }

    lock_path = raw_dir / snapshot_as_of / f".{ticker}.lock"
    input_artifacts: List[Dict[str, Any]] = []
    with data_guard.acquire_snapshot_lock(lock_path):
        for cap in raw_captures:
            meta = data_guard.save_immutable_snapshot(
                raw_dir=raw_dir,
                as_of=snapshot_as_of,
                source_name=cap["source_name"],
                raw_bytes=cap["raw_bytes"],
                http_status=cap["http_status"],
                url=cap["url"],
                headers=cap.get("headers"),
                fetched_utc=fetched_utc_str,
            )
            input_artifacts.append(meta)

        target_raw_bytes = json.dumps(payload["target"], sort_keys=True, indent=2).encode("utf-8")
        target_meta = data_guard.save_immutable_snapshot(
            raw_dir=raw_dir,
            as_of=snapshot_as_of,
            source_name=f"yfinance_{ticker}",
            raw_bytes=target_raw_bytes,
            http_status=200 if target is not None else 500,
            url=f"yfinance://ticker/{ticker}?auto_adjust=true",
            headers=None,
            fetched_utc=fetched_utc_str,
        )
        input_artifacts.append(target_meta)

        for peer_snap in peers:
            p_sym = peer_snap.get("ticker", "PEER")
            p_bytes = json.dumps(peer_snap, sort_keys=True, indent=2).encode("utf-8")
            p_meta = data_guard.save_immutable_snapshot(
                raw_dir=raw_dir,
                as_of=snapshot_as_of,
                source_name=f"yfinance_{p_sym}",
                raw_bytes=p_bytes,
                http_status=200,
                url=f"yfinance://ticker/{p_sym}?auto_adjust=true",
                headers=None,
                fetched_utc=fetched_utc_str,
            )
            input_artifacts.append(p_meta)

        row_count = int((target or {}).get("bar_count", 0))
        symbol_count = (1 if target is not None else 0) + len(peers)
        data_guard.write_manifest_and_quality(
            out_dir=out_path.parent,
            as_of=actual_as_of or "unknown",
            input_artifacts=input_artifacts,
            row_count=row_count,
            symbol_count=symbol_count,
            freshness=freshness,
            quality_checks=quality_checks,
            calendar_quality=calendar_quality,
            extra={
                "ticker": ticker,
                "price_adjustment_basis": PRICE_ADJUSTMENT_BASIS,
                "allow_degraded": bool(args.allow_degraded),
            },
        )

        out_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    if not freshness["passed"] and not args.allow_degraded:
        reasons_str = "; ".join(freshness.get("reasons") or ["data_gate_blocked"])
        print(
            f"BLOCKED (exit {data_guard.EXIT_DATA_GATE_BLOCKED}): US market freshness/integrity gate failed "
            f"[status={freshness['status']}]: {data_guard.redact_secrets(reasons_str)}",
            file=sys.stderr,
        )
        return data_guard.EXIT_DATA_GATE_BLOCKED

    print(f"OK: Market snapshot saved to {out_path}")
    if target is not None:
        print(f"  - {ticker}: price=${target['price']}, as_of={target['as_of']}, mcap={target['market_cap']}, EV/EBIT={target['ev_to_ebit']}x, FCF Yield={target['fcf_yield_pct']}%")
    print(f"  - 10Y Rf={macro['risk_free_rate_pct']}% ({macro['source']})")
    if not freshness["passed"] and args.allow_degraded:
        print(f"  - WARNING: --allow-degraded enabled (freshness status={freshness['status']})", file=sys.stderr)
    return data_guard.EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
