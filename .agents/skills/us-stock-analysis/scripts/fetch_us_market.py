#!/usr/bin/env python3
"""
US Market Data, Peer Multiples & 10Y Treasury Risk-Free Rate Fetcher ($0 cost)
10Y Treasury fallback cascade:
  1. FRED public CSV (DGS10, no API key)
  2. Optional FRED API JSON (if FRED_API_KEY env var is set)
  3. Live Yahoo Finance ^TNX (Close / 10 for %, / 1000 for decimal)
  4. Hardcoded 4.25% fallback only if all live sources fail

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
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

FRED_DGS10_CSV_URL = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=DGS10"
FRED_DGS10_API_URL = "https://api.stlouisfed.org/fred/series/observations"


def _safe_float(val: Any) -> Optional[float]:
    try:
        if val is None:
            return None
        f = float(val)
        return None if f != f else f
    except (TypeError, ValueError):
        return None


def fetch_10y_treasury_yield(yf_mod: Any = None) -> Dict[str, Any]:
    """
    Fetch latest US 10-Year Treasury Yield with 4-tier cascade:
      1. FRED DGS10 public CSV
      2. FRED API (optional FRED_API_KEY env var)
      3. Live Yahoo Finance ^TNX (divided by 10)
      4. Hardcoded 4.25% fallback
    """
    errors: List[str] = []

    # Tier 1: FRED public CSV (no API key)
    try:
        req = urllib.request.Request(FRED_DGS10_CSV_URL, headers={"User-Agent": "agy-usstock/1.1"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            text = resp.read().decode("utf-8")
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
            }
        errors.append("FRED CSV empty")
    except Exception as exc:
        errors.append(f"FRED CSV: {exc}")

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
            req = urllib.request.Request(
                f"{FRED_DGS10_API_URL}?{params}",
                headers={"User-Agent": "agy-usstock/1.1"},
            )
            with urllib.request.urlopen(req, timeout=10) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            for obs in data.get("observations", []):
                val_str = (obs.get("value") or "").strip()
                if val_str and val_str != ".":
                    latest_val = float(val_str) / 100.0
                    return {
                        "risk_free_rate": round(latest_val, 5),
                        "risk_free_rate_pct": round(latest_val * 100.0, 2),
                        "as_of_date": obs.get("date"),
                        "source": "FRED DGS10 API (10Y US Treasury)",
                    }
            errors.append("FRED API empty")
        except Exception as exc:
            errors.append(f"FRED API: {exc}")

    # Tier 3: Live Yahoo Finance ^TNX (CBOE 10-Year Treasury Yield Index = yield% * 10)
    if yf_mod is not None:
        try:
            tnx = yf_mod.Ticker("^TNX")
            hist = tnx.history(period="5d")
            if hist is not None and not hist.empty:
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
                    }
            errors.append("Yahoo ^TNX empty")
        except Exception as exc:
            errors.append(f"Yahoo ^TNX: {exc}")

    # Tier 4: Last-resort static fallback
    return {
        "risk_free_rate": 0.0425,
        "risk_free_rate_pct": 4.25,
        "as_of_date": None,
        "source": f"Fallback 4.25% (all live sources failed: {'; '.join(errors)})",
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
    hist = t.history(period="1y")

    ret_1m = ret_3m = ret_6m = ret_1y = None
    last_close = _safe_float(info.get("currentPrice") or info.get("regularMarketPrice"))
    if hist is not None and not hist.empty:
        closes = hist["Close"].dropna()
        if len(closes) > 0:
            last_close = float(closes.iloc[-1])
            if len(closes) >= 22:
                ret_1m = round((closes.iloc[-1] / closes.iloc[-22] - 1.0) * 100.0, 2)
            if len(closes) >= 64:
                ret_3m = round((closes.iloc[-1] / closes.iloc[-64] - 1.0) * 100.0, 2)
            if len(closes) >= 127:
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


def main() -> int:
    parser = argparse.ArgumentParser(description="Fetch US market snapshot, peer multiples, and 10Y Treasury yield")
    parser.add_argument("--ticker", required=True, help="Target US ticker (e.g., AAPL)")
    parser.add_argument("--peers", default="", help="Comma-separated peer tickers (e.g., MSFT,GOOGL,AMZN,META)")
    parser.add_argument("--out", default=None, help="Output JSON path (default: workspace/<TICKER>/market_context.json)")
    args = parser.parse_args()

    try:
        import yfinance as yf
    except ImportError:
        print("ERROR: yfinance not installed. Run with: uv run --python 3.12 --with yfinance python3 scripts/fetch_us_market.py ...", file=sys.stderr)
        return 1

    ticker = args.ticker.upper().strip()
    peer_list = [p.strip().upper() for p in args.peers.split(",") if p.strip() and p.strip().upper() != ticker]

    macro = fetch_10y_treasury_yield(yf)
    target = fetch_ticker_snapshot(yf, ticker)
    peers = [fetch_ticker_snapshot(yf, p) for p in peer_list]

    payload = {
        "fetched_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "macro": macro,
        "target": target,
        "peers": peers,
    }

    out_path = Path(args.out) if args.out else Path("workspace") / ticker / "market_context.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    print(f"OK: Market snapshot saved to {out_path}")
    print(f"  - {ticker}: price=${target['price']}, mcap={target['market_cap']}, EV/EBIT={target['ev_to_ebit']}x, FCF Yield={target['fcf_yield_pct']}%")
    print(f"  - 10Y Rf={macro['risk_free_rate_pct']}% ({macro['source']})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
