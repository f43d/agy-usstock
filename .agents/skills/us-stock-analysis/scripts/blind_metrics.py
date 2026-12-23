#!/usr/bin/env python3
"""
Chicago Booth Blinded Numeric Pass Generator
Strips ticker, company name, CIK, exact calendar dates, share price, and peer identifiers
from verified_metrics.json to eliminate brand/hindsight bias before reading narrative MD&A.

Usage:
  python3 scripts/blind_metrics.py --ticker AAPL
  python3 scripts/blind_metrics.py --input workspace/AAPL/verified_metrics.json --out-dir workspace/AAPL
"""

import argparse
import copy
import json
import sys
from pathlib import Path
from typing import Any, Dict, List


def blind_verified_metrics(data: Dict[str, Any]) -> Dict[str, Any]:
    """Return a strictly anonymized copy of verified_metrics.json."""
    src = copy.deepcopy(data)

    raw_meta = src.get("meta") or {}
    blinded_meta = {
        "entity_id": "ANONYMIZED_US_EQUITY",
        "accounting_standard": raw_meta.get("accounting_standard", "US GAAP"),
        "sector_module": raw_meta.get("sector_module", "non_financial"),
        "currency": raw_meta.get("currency", "USD"),
    }

    raw_periods = src.get("periods") or []
    n_periods = len(raw_periods)
    period_map: Dict[str, str] = {}
    blinded_periods: List[Dict[str, Any]] = []

    for idx, p in enumerate(raw_periods):
        offset = n_periods - 1 - idx
        label = "Year T" if offset == 0 else f"Year T-{offset}"
        old_id = p.get("period_id", f"P{idx}")
        period_map[old_id] = label

        p_clean = copy.deepcopy(p)
        p_clean["period_id"] = label
        p_clean.pop("period_end", None)
        p_clean.pop("filing_date", None)
        blinded_periods.append(p_clean)

    id_gate = copy.deepcopy(src.get("identity_gate") or {})
    if isinstance(id_gate.get("by_period"), dict):
        id_gate["by_period"] = {
            period_map.get(k, k): v for k, v in id_gate["by_period"].items()
        }

    val = copy.deepcopy(src.get("valuation_and_reverse_dcf"))
    if isinstance(val, dict):
        val.pop("price_usd", None)
        val.pop("risk_free_rate_source", None)

    peer_comp = copy.deepcopy(src.get("peer_comparison"))
    if isinstance(peer_comp, dict):
        peers = peer_comp.get("peers") or []
        blinded_peers: List[Dict[str, Any]] = []
        for idx, peer in enumerate(peers, start=1):
            p_copy = copy.deepcopy(peer)
            p_copy["peer_id"] = f"Peer_{idx}"
            p_copy.pop("ticker", None)
            p_copy.pop("short_name", None)
            blinded_peers.append(p_copy)
        peer_comp["peers"] = blinded_peers
        peer_comp["peer_tickers"] = [p["peer_id"] for p in blinded_peers]

    return {
        "meta": blinded_meta,
        "identity_gate": id_gate,
        "latest_yoy_growth": src.get("latest_yoy_growth"),
        "empirical_scores": src.get("empirical_scores"),
        "valuation_and_reverse_dcf": val,
        "peer_comparison": peer_comp,
        "periods": blinded_periods,
    }


def build_blinded_prompt(blinded: Dict[str, Any]) -> str:
    """Build a structured Chicago Booth Blinded Numeric Pass prompt."""
    return (
        "# Chicago Booth Blinded Numeric Pass (Pre-MD&A)\n\n"
        "You are evaluating an **anonymized US-listed company (`ANONYMIZED_US_EQUITY`)** using **strictly numeric financial statements and peer percentiles**. "
        "Do **NOT** attempt to guess the company name, brand, or calendar year, and do **NOT** read `filing_excerpts.md` or market news until this pass is saved.\n\n"
        "## Instructions\n"
        "Using only `blinded_metrics.json` below, write `blinded_verdict.md` covering:\n"
        "1. **Financial Trajectory (`Year T-k` -> `Year T`)**: Revenue/EBIT/FCF-ex-SBC growth direction, margin expansion or compression, and working-capital drift (`DSO`, `DIO`, `CCC`).\n"
        "2. **Earnings & Cash Quality**: Interpret Piotroski F-Score, Beneish M-Score, Sloan Accruals, `SBC / OCF`, and `FCF-ex-SBC / Net Income`.\n"
        "3. **Capital Allocation & Economic Moat**: Assess `ROIC - WACC` spread, `ROIIC`, `CapEx / D&A`, leverage, and net share count trend.\n"
        "4. **Valuation & Expectations Risk**: Compare `EV/EBIT`, `FCF Yield`, and Peer Percentile Ranks against the Reverse DCF implied 5-year FCF-ex-SBC CAGR.\n"
        "5. **Blinded Preliminary Stance**: Assign a purely numeric preliminary rating (`Attractive` / `Fairly Valued` / `Expensive` / `Avoid`), a `0-100` numeric quality score, and **3 forensic questions** that MD&A & footnotes must answer once unblinded.\n\n"
        "## Anonymized Financial Payload\n\n"
        "```json\n"
        f"{json.dumps(blinded, indent=2)}\n"
        "```\n"
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate Chicago Booth Blinded Numeric Pass from verified_metrics.json")
    parser.add_argument("--ticker", default=None, help="US stock ticker (uses workspace/<TICKER>/verified_metrics.json)")
    parser.add_argument("--input", default=None, help="Explicit path to verified_metrics.json")
    parser.add_argument("--out-dir", default=None, help="Output directory (default: same directory as input)")
    args = parser.parse_args()

    if args.input:
        in_path = Path(args.input)
    elif args.ticker:
        in_path = Path("workspace") / args.ticker.upper().strip() / "verified_metrics.json"
    else:
        print("ERROR: Provide --ticker <TICKER> or --input <path>.", file=sys.stderr)
        return 1

    if not in_path.exists():
        print(f"ERROR: Input file not found: {in_path}", file=sys.stderr)
        return 1

    out_dir = Path(args.out_dir) if args.out_dir else in_path.parent
    out_dir.mkdir(parents=True, exist_ok=True)

    raw_verified = json.loads(in_path.read_text(encoding="utf-8"))
    blinded = blind_verified_metrics(raw_verified)

    json_path = out_dir / "blinded_metrics.json"
    prompt_path = out_dir / "blinded_prompt.md"
    json_path.write_text(json.dumps(blinded, indent=2), encoding="utf-8")
    prompt_path.write_text(build_blinded_prompt(blinded), encoding="utf-8")

    print(f"OK: Blinded numeric pass generated ({len(blinded.get('periods') or [])} anonymized periods)")
    print(f"  - {json_path}")
    print(f"  - {prompt_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
