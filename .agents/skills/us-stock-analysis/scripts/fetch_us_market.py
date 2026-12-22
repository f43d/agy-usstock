#!/usr/bin/env python3
"""
US Market Data, Peer Multiples & FRED 10Y Treasury Risk-Free Rate Fetcher ($0 cost, no API keys)

Usage:
  uv run --python 3.12 --with yfinance python3 scripts/fetch_us_market.py \
      --ticker AAPL --peers MSFT,GOOGL,AMZN,META
"""

import argparse
import csv
import io
import json
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

FRED_DGS10_URL = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=DGS10"


def fetch_fred_10y_treasury() -> Dict[str, Any]:
    """Fetch latest US 10-Year Treasury Yield from FRED public CSV (no API key required)."""
    try:
        req = urllib.request.Request(FRED_DGS10_URL, headers={"User-Agent": "agy-usstock/1.0"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            text = resp.read().decode("utf-8")
        reader = csv.DictReader(io.StringIO(text))
        latest_date, latest_val = None, None
        for row in reader:
            val_str = (row.get("DGS10") or "").strip()
            if val_str and val_str != ".":
                latest_date = row.get("observation_date") or row.get("DATE")
                latest_val = float(val_str) / 100.0  # decimal (e.g., 0.0425)
        if latest_val is not None:
            return {
                "risk_free_rate": round(latest_val, 5),
                "risk_free_rate_pct": round(latest_val * 100.0, 2),
                "as_of_date": latest_date,
                "source": "FRED DGS10 (10Y US Treasury)",
            }
    except Exception as exc:
        return {
            "risk_free_rate": 0.0425,
            "risk_free_rate_pct": 4.25,
            "as_of_date": None,
            "source": f"Fallback 4.25% (FRED fetch failed: {exc})",
        }
    return {
        "risk_free_rate": 0.0425,
        "risk_free_rate_pct": 4.25,
        "as_of_date": None,
        "source": "Fallback 4.25%",
    }


def _safe_float(val: Any) -> Optional[float]:
    try:
        if val is None:
            return None
        f = float(val)
        return None if f != f else f
    except (TypeError, ValueError):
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

    return {
        "ticker": symbol,
        "short_name": info.get("shortName") or symbol,
        "sector": info.get("sector"),
        "industry": info.get("industry"),
        "price": round(last_close, 2) if last_close is not None else None,
        "market_cap": _safe_float(info.get("marketCap")),
        "enterprise_value": _safe_float(info.get("enterpriseValue")),
        "beta": _safe_float(info.get("beta")),
        "fifty_two_week_high": _safe_float(info.get("fiftyTwoWeekHigh")),
        "fifty_two_week_low": _safe_float(info.get("fiftyTwoWeekLow")),
        "trailing_pe": _safe_float(info.get("trailingPE")),
        "forward_pe": _safe_float(info.get("forwardPE")),
        "ev_to_ebitda": _safe_float(info.get("enterpriseToEbitda")),
        "ev_to_revenue": _safe_float(info.get("enterpriseToRevenue")),
        "price_to_book": _safe_float(info.get("priceToBook")),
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
    parser = argparse.ArgumentParser(description="Fetch US market snapshot, peer multiples, and FRED 10Y Treasury yield")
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

    macro = fetch_fred_10y_treasury()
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
    print(f"  - {ticker}: price=${target['price']}, mcap={target['market_cap']}, 10Y Rf={macro['risk_free_rate_pct']}%")
    return 0


if __name__ == "__main__":
    sys.exit(main())
