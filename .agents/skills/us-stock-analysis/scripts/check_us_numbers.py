#!/usr/bin/env python3
"""
Deterministic Post-Draft Number Gate for US Equity Reports (0.01 tolerance)
Extracts numeric figures ($B, $M, %, x) from workspace/<TICKER>/report_v1.md
and verifies them against verified_metrics.json and market_context.json.

Usage:
  python3 scripts/check_us_numbers.py --ticker AAPL
"""

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple

NUM_PATTERN = re.compile(
    r"(?P<val>-?\d+(?:,\d{3})*(?:\.\d+)?)\s*(?P<unit>%|pp|x|B|M|billion|million|億美元|億|倍|天)\b|\b(?:US\$|\$)(?P<dollar>-?\d+(?:,\d{3})*(?:\.\d+)?)\s*(?P<dunit>B|M|billion|million)?\b",
    re.IGNORECASE,
)


def flatten_numbers(obj: Any, prefix: str = "") -> List[Tuple[str, float]]:
    items: List[Tuple[str, float]] = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            p = f"{prefix}.{k}" if prefix else str(k)
            items.extend(flatten_numbers(v, p))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            items.extend(flatten_numbers(v, f"{prefix}[{i}]"))
    elif isinstance(obj, (int, float)) and not isinstance(obj, bool):
        fval = float(obj)
        items.append((prefix, fval))
        # Also expose 億美元 (USD 100M) scale for scale_usd_b / *_usd_b fields
        if "usd_b" in prefix or "scale_usd_b" in prefix:
            items.append((f"{prefix}[100M]", round(fval * 10.0, 2)))
        elif "scale_usd_m" in prefix:
            items.append((f"{prefix}[100M]", round(fval / 100.0, 2)))
    return items


def match_number(val: float, ref_nums: List[Tuple[str, float]], tol: float = 0.015) -> Tuple[bool, str]:
    for key, rval in ref_nums:
        if abs(val - rval) <= tol or (abs(rval) >= 10 and abs(val - rval) <= max(tol, abs(rval) * 0.001)):
            return True, f"{key} ({rval})"
        if abs(val - round(rval, 1)) <= 0.05 and abs(rval) >= 1.0:
            return True, f"{key} ({rval}, rounded)"
    return False, "UNMATCHED"


def main() -> int:
    parser = argparse.ArgumentParser(description="Deterministic number verification gate for US equity reports")
    parser.add_argument("--ticker", required=True, help="Ticker symbol (e.g., AAPL)")
    parser.add_argument("--workspace", default=None, help="Workspace directory (default: workspace/<TICKER>)")
    parser.add_argument("--md", default=None, help="Explicit markdown report path (default: report_zh_v1.md then report_v1.md)")
    args = parser.parse_args()

    ticker = args.ticker.upper().strip()
    ws = Path(args.workspace) if args.workspace else Path("workspace") / ticker
    if args.md:
        report_path = Path(args.md)
    elif (ws / "report_zh_v1.md").exists():
        report_path = ws / "report_zh_v1.md"
    else:
        report_path = ws / "report_v1.md"
    verified_path = ws / "verified_metrics.json"
    market_path = ws / "market_context.json"

    if not report_path.exists():
        print(f"ERROR: Report draft not found at {report_path}", file=sys.stderr)
        return 1
    if not verified_path.exists():
        print(f"ERROR: Verified metrics not found at {verified_path}", file=sys.stderr)
        return 1

    ref_nums = flatten_numbers(json.loads(verified_path.read_text(encoding="utf-8")), "verified")
    if market_path.exists():
        ref_nums.extend(flatten_numbers(json.loads(market_path.read_text(encoding="utf-8")), "market"))

    lines = report_path.read_text(encoding="utf-8").splitlines()
    matched_rows: List[str] = []
    unmatched_rows: List[str] = []

    in_frontmatter = False
    for idx, line in enumerate(lines, start=1):
        if idx == 1 and line.strip() == "---":
            in_frontmatter = True
            continue
        if in_frontmatter:
            if line.strip() == "---":
                in_frontmatter = False
            continue

        for m in NUM_PATTERN.finditer(line):
            raw_str = m.group("val") or m.group("dollar")
            unit = m.group("unit") or m.group("dunit") or "$"
            if not raw_str:
                continue
            val = float(raw_str.replace(",", ""))
            # Ignore trivial years / small integer counts like 2025 or 10-K
            if unit == "$" and 1990 <= val <= 2035:
                continue
            ok, src = match_number(val, ref_nums)
            snippet = line.strip()[:90].replace("|", "/")
            row = f"| L{idx} | `{m.group(0).strip()}` | `{src}` | {snippet} |"
            if ok:
                matched_rows.append(row)
            else:
                unmatched_rows.append(row)

    total = len(matched_rows) + len(unmatched_rows)
    match_rate = round((len(matched_rows) / total) * 100.0, 1) if total else 100.0

    md = [
        f"# Deterministic Number Check: {ticker}",
        f"- Total extracted figures: **{total}**",
        f"- Matched to verified JSON: **{len(matched_rows)}** ({match_rate}%)",
        f"- Needs auditor review (unmatched / narrative / footnote figures): **{len(unmatched_rows)}**",
        "",
        "## Unmatched Figures (Review in `us-auditor`)",
        "| Line | Extracted | Status | Context |",
        "|------|-----------|--------|---------|",
        *(unmatched_rows if unmatched_rows else ["| - | None | PASS | All extracted numbers matched verified JSON |"]),
        "",
        "## Verified Matches (Sample / Full)",
        "| Line | Extracted | Matched Source Field | Context |",
        "|------|-----------|----------------------|---------|",
        *matched_rows[:80],
    ]

    out_path = ws / "number_check.md"
    out_path.write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"OK: {out_path} ({len(matched_rows)}/{total} matched, {match_rate}%)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
