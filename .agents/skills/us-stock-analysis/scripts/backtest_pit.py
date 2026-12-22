#!/usr/bin/env python3
"""
Point-in-Time (PIT) US Fundamental Factor Backtester — Zero Look-Ahead Bias
Aligns SEC 10-K financials strictly by `filing_date` (as-filed) and pairs them with
historical split-adjusted prices from yfinance to compute true PIT valuation multiples
and forward 6M/12M excess returns.

Supports both:
  1. Live mode:    --tickers AAPL,MSFT,GOOGL,META,AMZN --start 2021-01-01 --end 2025-12-31 --identity "Name email"
  2. Fixture mode: --fixture tests/sample_pit_fixture.json (offline deterministic test)

Usage:
  uv run --python 3.12 --with edgartools --with yfinance --with pandas --with numpy \
      python3 scripts/backtest_pit.py --tickers AAPL,MSFT,GOOGL,META,AMZN \
      --start 2021-01-01 --end 2025-12-31 --identity "YourName your@email.com"
"""

import argparse
import json
import math
import os
import sys
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

# Import deterministic metric calculators from sibling module
SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from verify_us_financials import (
    compute_beneish_m_score,
    compute_period_metrics,
    compute_piotroski_f_score,
    safe_div,
)


def _rank_percentile(values: Dict[str, Optional[float]], higher_is_better: bool = True) -> Dict[str, float]:
    """Convert raw factor values across a peer universe into [0.0, 1.0] percentile ranks."""
    valid = [(k, v) for k, v in values.items() if v is not None]
    if not valid:
        return {k: 0.5 for k in values}
    valid.sort(key=lambda x: x[1], reverse=not higher_is_better)
    n = len(valid)
    ranks: Dict[str, float] = {k: 0.5 for k in values}
    if n == 1:
        ranks[valid[0][0]] = 1.0
        return ranks
    for idx, (k, _) in enumerate(valid):
        ranks[k] = round(idx / (n - 1), 4)
    return ranks


def _price_on_or_after(price_series: List[Tuple[str, float]], target_date: str) -> Optional[Tuple[str, float]]:
    """Return first (date, adj_close) on or strictly after target_date."""
    for d, p in price_series:
        if d >= target_date:
            return d, p
    return None


def _forward_return(price_series: List[Tuple[str, float]], start_date: str, days: int) -> Optional[float]:
    """Compute forward total return from first trading day > start_date to start_date + days."""
    d0 = (datetime.strptime(start_date, "%Y-%m-%d") + timedelta(days=1)).strftime("%Y-%m-%d")
    d1 = (datetime.strptime(start_date, "%Y-%m-%d") + timedelta(days=days)).strftime("%Y-%m-%d")
    p0 = _price_on_or_after(price_series, d0)
    p1 = _price_on_or_after(price_series, d1)
    if not p0 or not p1 or p0[1] <= 0:
        return None
    return round((p1[1] / p0[1] - 1.0) * 100.0, 2)


def _score_universe_at_date(
    rebalance_date: str,
    fundamentals_by_ticker: Dict[str, List[Dict[str, Any]]],
    prices_by_ticker: Dict[str, List[Tuple[str, float]]],
) -> List[Dict[str, Any]]:
    """
    Strictly point-in-time scoring at `rebalance_date`:
    Only filings with `filing_date <= rebalance_date` are visible.
    """
    raw_factors: Dict[str, Dict[str, Any]] = {}

    for ticker, periods in fundamentals_by_ticker.items():
        # Strictly filter to filings already public on or before rebalance_date
        visible = [
            p for p in periods
            if p.get("filing_date") and p["filing_date"] <= rebalance_date
        ]
        visible.sort(key=lambda x: x["period_end"])
        if len(visible) < 2:
            continue

        curr_m = compute_period_metrics(visible[-1])
        prev_m = compute_period_metrics(visible[-2])
        piotroski = compute_piotroski_f_score(curr_m, prev_m)
        beneish = compute_beneish_m_score(curr_m, prev_m)

        c, p = curr_m["_raw"], prev_m["_raw"]
        sloan = None
        if None not in (c["ni"], c["ocf"], c["ta"], p["ta"]):
            avg_ta = (c["ta"] + p["ta"]) / 2.0
            sloan = safe_div(c["ni"] - c["ocf"], avg_ta)

        # Compute TRUE point-in-time market cap using as-filed diluted shares * historical close
        px_entry = _price_on_or_after(prices_by_ticker.get(ticker, []), rebalance_date)
        pit_price = px_entry[1] if px_entry else None
        pit_mcap = (pit_price * c["shares"]) if (pit_price and c["shares"]) else None
        pit_fcf_ex_sbc_yield = safe_div(c["fcf_ex_sbc"], pit_mcap) if (pit_mcap and c["fcf_ex_sbc"] is not None) else None

        raw_factors[ticker] = {
            "ticker": ticker,
            "latest_period": visible[-1]["period_id"],
            "filing_date_used": visible[-1]["filing_date"],
            "pit_price": round(pit_price, 2) if pit_price else None,
            "piotroski_f": piotroski["score"],
            "beneish_m": beneish.get("m_score"),
            "roic_pct": curr_m["margins_and_quality_pct"].get("roic_pct"),
            "pit_fcf_ex_sbc_yield_pct": round(pit_fcf_ex_sbc_yield * 100.0, 2) if pit_fcf_ex_sbc_yield is not None else None,
            "sloan_accruals_pct": round(sloan * 100.0, 2) if sloan is not None else None,
            "fwd_6m_return_pct": _forward_return(prices_by_ticker.get(ticker, []), rebalance_date, 182),
            "fwd_12m_return_pct": _forward_return(prices_by_ticker.get(ticker, []), rebalance_date, 365),
        }

    if not raw_factors:
        return []

    # Cross-sectional percentile ranks (equal-weighted 4-pillar empirical composite)
    r_fscore = _rank_percentile({t: d["piotroski_f"] for t, d in raw_factors.items()}, higher_is_better=True)
    r_roic = _rank_percentile({t: d["roic_pct"] for t, d in raw_factors.items()}, higher_is_better=True)
    r_yield = _rank_percentile({t: d["pit_fcf_ex_sbc_yield_pct"] for t, d in raw_factors.items()}, higher_is_better=True)
    r_accrual = _rank_percentile({t: d["sloan_accruals_pct"] for t, d in raw_factors.items()}, higher_is_better=False)

    ranked: List[Dict[str, Any]] = []
    for t, d in raw_factors.items():
        # Penalize Beneish M-Score > -1.78
        beneish_penalty = 0.15 if (d["beneish_m"] is not None and d["beneish_m"] > -1.78) else 0.0
        composite = round(
            (0.25 * r_fscore[t] + 0.25 * r_roic[t] + 0.30 * r_yield[t] + 0.20 * r_accrual[t] - beneish_penalty) * 100.0,
            2,
        )
        d["composite_score"] = composite
        ranked.append(d)

    ranked.sort(key=lambda x: x["composite_score"], reverse=True)
    for i, row in enumerate(ranked, start=1):
        row["rank"] = i
    return ranked


def load_live_data(
    tickers: List[str], start_date: str, end_date: str, identity: str
) -> Tuple[Dict[str, List[Dict[str, Any]]], Dict[str, List[Tuple[str, float]]]]:
    from edgar import Company, set_identity
    import yfinance as yf
    from fetch_edgar import _extract_company_facts_periods

    set_identity(identity)
    fundamentals: Dict[str, List[Dict[str, Any]]] = {}
    prices: Dict[str, List[Tuple[str, float]]] = {}

    fetch_end = (datetime.strptime(end_date, "%Y-%m-%d") + timedelta(days=380)).strftime("%Y-%m-%d")

    for t in tickers:
        print(f"Fetching PIT EDGAR + price history for {t}...")
        comp = Company(t)
        facts_obj = comp.get_facts()
        facts_json = facts_obj.to_json() if hasattr(facts_obj, "to_json") else getattr(facts_obj, "_data", {})
        if isinstance(facts_json, str):
            facts_json = json.loads(facts_json)
        fundamentals[t] = _extract_company_facts_periods(facts_json, max_years=10)

        hist = yf.Ticker(t).history(start=start_date, end=fetch_end, auto_adjust=True)
        series: List[Tuple[str, float]] = []
        if hist is not None and not hist.empty:
            for idx, row in hist.iterrows():
                val = row["Close"]
                if val == val:
                    series.append((idx.strftime("%Y-%m-%d"), float(val)))
        prices[t] = series

    return fundamentals, prices


def run_backtest(
    fundamentals: Dict[str, List[Dict[str, Any]]],
    prices: Dict[str, List[Tuple[str, float]]],
    rebalance_dates: List[str],
    top_k: int = 2,
) -> Dict[str, Any]:
    period_results: List[Dict[str, Any]] = []
    top_returns_12m: List[float] = []
    univ_returns_12m: List[float] = []
    excess_returns_12m: List[float] = []

    for rdate in rebalance_dates:
        ranked = _score_universe_at_date(rdate, fundamentals, prices)
        if not ranked:
            continue
        top_picks = ranked[: min(top_k, len(ranked))]
        valid_top = [r["fwd_12m_return_pct"] for r in top_picks if r["fwd_12m_return_pct"] is not None]
        valid_all = [r["fwd_12m_return_pct"] for r in ranked if r["fwd_12m_return_pct"] is not None]

        top_avg = round(sum(valid_top) / len(valid_top), 2) if valid_top else None
        univ_avg = round(sum(valid_all) / len(valid_all), 2) if valid_all else None
        spread = round(top_avg - univ_avg, 2) if (top_avg is not None and univ_avg is not None) else None

        if top_avg is not None and univ_avg is not None and spread is not None:
            top_returns_12m.append(top_avg)
            univ_returns_12m.append(univ_avg)
            excess_returns_12m.append(spread)

        period_results.append({
            "rebalance_date": rdate,
            "top_picks": [r["ticker"] for r in top_picks],
            "top_k_fwd_12m_pct": top_avg,
            "universe_ew_fwd_12m_pct": univ_avg,
            "excess_return_12m_pp": spread,
            "rankings": ranked,
        })

    def _compound(rets: List[float]) -> Optional[float]:
        if not rets:
            return None
        acc = 1.0
        for r in rets:
            acc *= 1.0 + r / 100.0
        return round((acc - 1.0) * 100.0, 2)

    hit_rate = (
        round(sum(1 for x in excess_returns_12m if x > 0) / len(excess_returns_12m) * 100.0, 1)
        if excess_returns_12m else None
    )
    avg_spread = round(sum(excess_returns_12m) / len(excess_returns_12m), 2) if excess_returns_12m else None
    std_spread = (
        round(
            math.sqrt(sum((x - avg_spread) ** 2 for x in excess_returns_12m) / max(1, len(excess_returns_12m) - 1)),
            2,
        )
        if (avg_spread is not None and len(excess_returns_12m) > 1) else None
    )

    return {
        "summary": {
            "rebalance_count": len(period_results),
            "top_k": top_k,
            "top_k_cumulative_12m_pct": _compound(top_returns_12m),
            "universe_ew_cumulative_12m_pct": _compound(univ_returns_12m),
            "avg_annual_excess_pp": avg_spread,
            "excess_std_pp": std_spread,
            "hit_rate_pct": hit_rate,
            "bias_caveat": (
                "Point-in-time filing_date alignment prevents look-ahead bias on financial statements, "
                "but a hand-picked ticker list of current survivors still carries universe-selection survivorship bias."
            ),
        },
        "periods": period_results,
    }


def render_markdown_summary(results: Dict[str, Any]) -> str:
    s = results["summary"]
    lines = [
        "# Point-in-Time (PIT) US Factor Backtest Summary",
        "",
        f"- **Rebalance Periods**: {s['rebalance_count']} (Top-{s['top_k']} equal-weight vs. Universe equal-weight)",
        f"- **Top-{s['top_k']} Cumulative 12M Return**: `{s['top_k_cumulative_12m_pct']}%`",
        f"- **Universe Equal-Weight Cumulative 12M Return**: `{s['universe_ew_cumulative_12m_pct']}%`",
        f"- **Average Annual Excess Return**: `{s['avg_annual_excess_pp']} pp` (Hit Rate: `{s['hit_rate_pct']}%`)",
        f"- **Methodological Caveat**: {s['bias_caveat']}",
        "",
        "## Rebalance Period Breakdown",
        "| Rebalance Date | Top Picks | Top-K 12M (%) | Universe 12M (%) | Excess (pp) |",
        "|----------------|-----------|---------------|------------------|-------------|",
    ]
    for p in results["periods"]:
        lines.append(
            f"| {p['rebalance_date']} | {', '.join(p['top_picks'])} | {p['top_k_fwd_12m_pct']} | {p['universe_ew_fwd_12m_pct']} | {p['excess_return_12m_pp']} |"
        )
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="Point-in-Time US Equity Factor Backtester")
    parser.add_argument("--tickers", default="", help="Comma-separated US tickers (e.g., AAPL,MSFT,GOOGL,META,AMZN)")
    parser.add_argument("--start", default="2021-01-01", help="Backtest start date YYYY-MM-DD")
    parser.add_argument("--end", default="2025-12-31", help="Backtest end date YYYY-MM-DD")
    parser.add_argument("--top-k", type=int, default=2, help="Number of top-ranked stocks to hold each rebalance")
    parser.add_argument("--identity", default=os.environ.get("EDGAR_IDENTITY", ""), help='SEC User-Agent e.g. "Name email"')
    parser.add_argument("--fixture", default=None, help="Optional offline JSON fixture for deterministic testing")
    parser.add_argument("--out-dir", default="workspace/backtest", help="Output directory")
    args = parser.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    if args.fixture:
        fx = json.loads(Path(args.fixture).read_text(encoding="utf-8"))
        fundamentals = fx["fundamentals"]
        prices = {k: [(d, float(p)) for d, p in v] for k, v in fx["prices"].items()}
        rebalance_dates = fx["rebalance_dates"]
    else:
        tickers = [t.strip().upper() for t in args.tickers.split(",") if t.strip()]
        if len(tickers) < 2:
            print("ERROR: Provide at least 2 tickers via --tickers (or use --fixture).", file=sys.stderr)
            return 1
        if not args.identity or "@" not in args.identity:
            print('ERROR: SEC EDGAR requires --identity "Name email@domain.com" or EDGAR_IDENTITY env var.', file=sys.stderr)
            return 1
        fundamentals, prices = load_live_data(tickers, args.start, args.end, args.identity)
        y0 = int(args.start[:4])
        y1 = int(args.end[:4])
        # Annual April 1 rebalance (after calendar-year 10-Ks are filed in Feb/Mar)
        rebalance_dates = [f"{yr}-04-01" for yr in range(y0, y1 + 1)]

    results = run_backtest(fundamentals, prices, rebalance_dates, top_k=args.top_k)
    json_path = out_dir / "pit_results.json"
    md_path = out_dir / "pit_summary.md"
    json_path.write_text(json.dumps(results, indent=2), encoding="utf-8")
    md_path.write_text(render_markdown_summary(results), encoding="utf-8")

    s = results["summary"]
    print(f"OK: PIT backtest complete ({s['rebalance_count']} periods)")
    print(f"  Top-{s['top_k']} Cum 12M: {s['top_k_cumulative_12m_pct']}% vs Universe: {s['universe_ew_cumulative_12m_pct']}% (Avg Excess: {s['avg_annual_excess_pp']} pp, Hit Rate: {s['hit_rate_pct']}%)")
    print(f"  - {json_path}")
    print(f"  - {md_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
