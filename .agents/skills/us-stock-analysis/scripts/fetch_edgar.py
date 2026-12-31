#!/usr/bin/env python3
"""
SEC EDGAR XBRL + Targeted Footnote & Form 4 Extractor (via edgartools >= 6.7.0)
Zero API keys required — only a polite SEC User-Agent identity ("Name email@domain.com").

Usage:
  uv run --python 3.12 --with edgartools python3 scripts/fetch_edgar.py \
      --ticker AAPL --identity "YourName your@email.com" --years 4
"""

import argparse
import json
import os
import re
import sys
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence

_SCRIPT_DIR = Path(__file__).resolve().parent
if str(_SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPT_DIR))

import data_guard

# Standardized US-GAAP XBRL concept priority lists (checked in order)
CONCEPT_MAP: Dict[str, List[str]] = {
    # Income statement
    "revenue": [
        "RevenueFromContractWithCustomerExcludingAssessedTax",
        "Revenues",
        "SalesRevenueNet",
        "RevenueFromContractWithCustomerIncludingAssessedTax",
        "SalesRevenueGoodsNet",
    ],
    "cost_of_revenue": [
        "CostOfGoodsAndServicesSold",
        "CostOfRevenue",
        "CostOfGoodsSold",
    ],
    "gross_profit": ["GrossProfit"],
    "rd_expense": [
        "ResearchAndDevelopmentExpense",
        "ResearchAndDevelopmentExpenseExcludingAcquiredInProcessCost",
    ],
    "sga_expense": [
        "SellingGeneralAndAdministrativeExpense",
        "GeneralAndAdministrativeExpense",
    ],
    "operating_income": ["OperatingIncomeLoss"],
    "interest_expense": [
        "InterestExpense",
        "InterestExpenseDebt",
        "InterestIncomeExpenseNet",
    ],
    "pretax_income": [
        "IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest",
        "IncomeLossFromContinuingOperationsBeforeIncomeTaxesMinorityInterestAndIncomeLossFromEquityMethodInvestments",
    ],
    "tax_expense": ["IncomeTaxExpenseBenefit"],
    "net_income": ["NetIncomeLoss", "ProfitLoss"],
    "diluted_shares": [
        "WeightedAverageNumberOfDilutedSharesOutstanding",
        "WeightedAverageNumberOfSharesOutstandingBasic",
    ],
    # Cash flow statement
    "ocf": ["NetCashProvidedByUsedInOperatingActivities"],
    "icf": ["NetCashProvidedByUsedInInvestingActivities"],
    "fcf_financing": ["NetCashProvidedByUsedInFinancingActivities"],
    "capex": [
        "PaymentsToAcquirePropertyPlantAndEquipment",
        "PaymentsToAcquireProductiveAssets",
    ],
    "depreciation_amortization": [
        "DepreciationDepletionAndAmortization",
        "DepreciationAndAmortization",
        "Depreciation",
    ],
    "sbc": [
        "ShareBasedCompensation",
        "AllocatedShareBasedCompensationExpense",
    ],
    "buybacks": [
        "PaymentsForRepurchaseOfCommonStock",
        "StockRepurchasedDuringPeriodValue",
    ],
    "dividends_paid": [
        "PaymentsOfDividends",
        "PaymentsOfDividendsCommonStock",
    ],
    "fx_effect_on_cash": [
        "EffectOfExchangeRateOnCashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents",
        "EffectOfExchangeRateOnCashAndCashEquivalents",
    ],
    # Balance sheet
    "cash_and_equivalents": [
        "CashAndCashEquivalentsAtCarryingValue",
        "CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents",
    ],
    "short_term_investments": [
        "MarketableSecuritiesCurrent",
        "ShortTermInvestments",
        "AvailableForSaleSecuritiesDebtSecuritiesCurrent",
    ],
    "accounts_receivable": [
        "AccountsReceivableNetCurrent",
        "ReceivablesNetCurrent",
    ],
    "vendor_non_trade_receivables": [
        "NontradeReceivablesCurrent",
        "OtherReceivablesNetCurrent",
    ],
    "inventory": ["InventoryNet", "InventoryFinishedGoodsNetOfReserves"],
    "current_assets": ["AssetsCurrent"],
    "ppe_net": ["PropertyPlantAndEquipmentNet"],
    "goodwill": ["Goodwill"],
    "intangible_assets": [
        "IntangibleAssetsNetExcludingGoodwill",
        "FiniteLivedIntangibleAssetsNet",
    ],
    "total_assets": ["Assets"],
    "accounts_payable": ["AccountsPayableCurrent"],
    "deferred_revenue_current": [
        "ContractWithCustomerLiabilityCurrent",
        "DeferredRevenueCurrent",
    ],
    "short_term_debt": [
        "DebtCurrent",
        "NotesPayableCurrent",
        "ShortTermBorrowings",
        "CommercialPaper",
        "LongTermDebtCurrent",
    ],
    "current_liabilities": ["LiabilitiesCurrent"],
    "long_term_debt": [
        "LongTermDebtNoncurrent",
        "LongTermNotesPayable",
        "LongTermNotesAndLoans",
        "LongTermDebt",
    ],
    "operating_lease_liability_noncurrent": [
        "OperatingLeaseLiabilityNoncurrent",
    ],
    "operating_lease_liability_current": [
        "OperatingLeaseLiabilityCurrent",
    ],
    "total_liabilities": ["Liabilities"],
    "total_equity": [
        "StockholdersEquity",
        "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest",
    ],
}

FLOW_FIELDS = {
    "revenue", "cost_of_revenue", "gross_profit", "rd_expense", "sga_expense",
    "operating_income", "interest_expense", "pretax_income", "tax_expense",
    "net_income", "ocf", "icf", "fcf_financing", "capex",
    "depreciation_amortization", "sbc", "buybacks", "dividends_paid",
    "fx_effect_on_cash",
}

FORENSIC_KEYWORDS = [
    "vendor non-trade receivables",
    "non-trade receivables",
    "intangible assets",
    "goodwill",
    "stock-based compensation",
    "share-based compensation",
    "maturities of debt",
    "term debt",
    "operating lease",
    "segment information",
    "remaining performance obligations",
]


def _section_for_field(field: str) -> str:
    if field in {
        "revenue", "cost_of_revenue", "gross_profit", "rd_expense", "sga_expense",
        "operating_income", "interest_expense", "pretax_income", "tax_expense",
        "net_income", "diluted_shares",
    }:
        return "income_statement"
    if field in {
        "ocf", "icf", "fcf_financing", "capex", "depreciation_amortization",
        "sbc", "buybacks", "dividends_paid", "fx_effect_on_cash",
    }:
        return "cash_flow"
    return "balance_sheet"


def _to_iso_date(val: Any) -> Optional[str]:
    if val is None:
        return None
    if isinstance(val, datetime):
        return val.strftime("%Y-%m-%d")
    if isinstance(val, date):
        return val.isoformat()
    s = str(val).strip()
    if not s or s.lower() == "none":
        return None
    return s[:10] if len(s) >= 10 else s


def _to_float(val: Any) -> Optional[float]:
    if val is None:
        return None
    try:
        f = float(val)
        return None if f != f else f
    except (TypeError, ValueError):
        return None


def _get_attr(obj: Any, *names: str, default: Any = None) -> Any:
    if isinstance(obj, dict):
        for n in names:
            if n in obj and obj[n] is not None:
                return obj[n]
        return default
    for n in names:
        if hasattr(obj, n):
            v = getattr(obj, n)
            if v is not None:
                return v
    return default


def _normalize_facts_to_us_gaap_index(facts_obj: Any) -> Dict[str, List[Dict[str, Any]]]:
    """
    Build a concept -> list[normalized_row] index compatible with:
      1. edgartools 6.7.0+ EntityFacts._facts (list of FinancialFact objects/dicts)
      2. Legacy SEC companyfacts JSON dicts ({'facts': {'us-gaap': {...}}})
    """
    index: Dict[str, List[Dict[str, Any]]] = {}

    # Path A: edgartools 6.7.0+ EntityFacts._facts
    raw_facts = getattr(facts_obj, "_facts", None)
    if raw_facts is not None and isinstance(raw_facts, Iterable) and not isinstance(raw_facts, (str, bytes, dict)):
        for f in raw_facts:
            raw_concept = str(_get_attr(f, "concept", "tag", default="") or "").strip()
            if not raw_concept:
                continue
            taxonomy = str(_get_attr(f, "taxonomy", default="") or "").strip().lower()
            if ":" in raw_concept:
                prefix, bare = raw_concept.split(":", 1)
                if prefix.lower() != "us-gaap":
                    continue
            else:
                if taxonomy and taxonomy != "us-gaap":
                    continue
                bare = raw_concept

            # Skip dimensional/segment breakdowns when present on FinancialFact
            dims = _get_attr(f, "dimensions", "dimension", "segment", default=None)
            if dims:
                continue

            val = _to_float(_get_attr(f, "numeric_value", "value", "val"))
            if val is None:
                continue

            unit = str(_get_attr(f, "unit", default="") or "").strip()
            form = str(_get_attr(f, "form_type", "form", default="") or "").strip().upper()
            start = _to_iso_date(_get_attr(f, "period_start", "start"))
            end = _to_iso_date(_get_attr(f, "period_end", "end"))
            filed = _to_iso_date(_get_attr(f, "filing_date", "filed"))
            fy = _get_attr(f, "fiscal_year", "fy")

            index.setdefault(bare, []).append({
                "val": val,
                "unit": unit,
                "form": form,
                "start": start,
                "end": end,
                "filed": filed,
                "fy": fy,
            })
        if index:
            return index

    # Path B: Raw SEC companyfacts JSON dict (legacy edgartools or fixture)
    facts_json: Any = None
    if isinstance(facts_obj, dict):
        facts_json = facts_obj
    elif hasattr(facts_obj, "to_json"):
        try:
            facts_json = facts_obj.to_json()
        except Exception:
            facts_json = getattr(facts_obj, "_data", None)
    else:
        facts_json = getattr(facts_obj, "_data", None)

    if isinstance(facts_json, str):
        facts_json = json.loads(facts_json)

    if isinstance(facts_json, dict):
        us_gaap = facts_json.get("facts", {}).get("us-gaap", {})
        for bare, cdata in us_gaap.items():
            units = cdata.get("units", {})
            for unit_key, entries in units.items():
                for row in entries:
                    val = _to_float(row.get("val"))
                    if val is None:
                        continue
                    index.setdefault(bare, []).append({
                        "val": val,
                        "unit": unit_key,
                        "form": str(row.get("form", "")).upper(),
                        "start": _to_iso_date(row.get("start")),
                        "end": _to_iso_date(row.get("end")),
                        "filed": _to_iso_date(row.get("filed")),
                        "fy": row.get("fy"),
                    })

    return index


def _extract_company_facts_periods(
    facts_source: Any, max_years: int = 4
) -> List[Dict[str, Any]]:
    """Extract annual (10-K) periods from EntityFacts or companyfacts JSON with exact filing_date."""
    us_gaap_index = _normalize_facts_to_us_gaap_index(facts_source)
    period_buckets: Dict[str, Dict[str, Any]] = {}

    for field, concepts in CONCEPT_MAP.items():
        expected_unit = "shares" if field == "diluted_shares" else "usd"
        for concept in concepts:
            entries = us_gaap_index.get(concept)
            if not entries:
                continue

            matched_rows: List[Dict[str, Any]] = []
            for row in entries:
                form = row.get("form", "")
                if form not in ("10-K", "10-K/A"):
                    continue
                unit_norm = (row.get("unit") or "").lower()
                if unit_norm and unit_norm != expected_unit:
                    continue
                end_date = row.get("end")
                val = row.get("val")
                if not end_date or val is None:
                    continue

                # For flow metrics, require full-year duration (~320–390 days)
                if field in FLOW_FIELDS:
                    start_date = row.get("start")
                    if not start_date:
                        continue
                    try:
                        d0 = datetime.strptime(start_date, "%Y-%m-%d")
                        d1 = datetime.strptime(end_date, "%Y-%m-%d")
                        days = (d1 - d0).days
                        if days < 320 or days > 390:
                            continue
                    except ValueError:
                        continue

                matched_rows.append(row)

            if not matched_rows:
                continue

            matched_rows.sort(key=lambda r: r.get("filed") or "", reverse=True)

            found_any = False
            sec = _section_for_field(field)
            for row in matched_rows:
                end_date = row["end"]
                filed = row.get("filed")
                fy = row.get("fy")
                period_id = f"FY{end_date[:4]}"
                bucket = period_buckets.setdefault(
                    period_id,
                    {
                        "period_id": period_id,
                        "period_type": "FY",
                        "period_end": end_date,
                        "filing_date": filed,
                        "fiscal_year": fy,
                        "unit_multiplier": 1.0,
                        "income_statement": {},
                        "balance_sheet": {},
                        "cash_flow": {},
                        "xbrl_tags_used": {},
                    },
                )
                # Keep the earliest original 10-K filing_date for PIT integrity
                if filed and (not bucket["filing_date"] or filed < bucket["filing_date"]):
                    bucket["filing_date"] = filed

                if field not in bucket[sec]:
                    bucket[sec][field] = float(row["val"])
                    bucket["xbrl_tags_used"][field] = concept
                    found_any = True

            if found_any:
                break

    # Derive gross_profit and total_liabilities if omitted in XBRL
    for b in period_buckets.values():
        inc = b["income_statement"]
        if "gross_profit" not in inc and "revenue" in inc and "cost_of_revenue" in inc:
            inc["gross_profit"] = inc["revenue"] - inc["cost_of_revenue"]
        bs = b["balance_sheet"]
        if "total_liabilities" not in bs and "total_assets" in bs and "total_equity" in bs:
            bs["total_liabilities"] = bs["total_assets"] - bs["total_equity"]

    valid = [
        b
        for b in period_buckets.values()
        if b["balance_sheet"].get("total_assets") is not None
        or b["income_statement"].get("revenue") is not None
    ]
    valid.sort(key=lambda x: x["period_end"])
    return valid[-max_years:]


def _safe_extract_section(
    filing_obj: Any,
    filing: Any,
    item_keys: Sequence[str],
    attr_names: Sequence[str] = (),
    regex_start: Optional[str] = None,
    regex_end: Optional[str] = None,
) -> str:
    """
    Safely extract a 10-K / 10-Q section without relying on `"Item 7" in tenk`
    (which raises TypeError in edgartools 6.7.0).
    """
    for attr in attr_names:
        try:
            val = getattr(filing_obj, attr, None)
            if val is not None:
                text = str(val).strip()
                if len(text) > 100:
                    return text
        except Exception:
            pass

    for key in item_keys:
        try:
            val = filing_obj[key]
            if val is not None:
                text = str(val).strip()
                if len(text) > 100:
                    return text
        except Exception:
            pass

    if regex_start:
        full_text = ""
        for method in ("markdown", "text"):
            if hasattr(filing, method):
                try:
                    candidate = getattr(filing, method)()
                    if candidate and len(str(candidate)) > 500:
                        full_text = str(candidate)
                        break
                except Exception:
                    pass
        if full_text:
            starts = list(re.finditer(regex_start, full_text, flags=re.IGNORECASE))
            for m in reversed(starts):
                pos = m.start()
                tail = full_text[pos:]
                if regex_end:
                    end_m = re.search(regex_end, tail[200:], flags=re.IGNORECASE)
                    chunk = tail[: 200 + end_m.start()] if end_m else tail
                else:
                    chunk = tail
                if len(chunk.strip()) > 400:
                    return chunk.strip()

    return ""


def _extract_numbered_notes(
    notes_text: str,
    note_numbers: Sequence[int] = (6, 8, 14),
    max_chars_per_note: int = 8000,
) -> str:
    """Extract critical numbered footnotes (Note 6, Note 8, Note 14) from Item 8 without truncation."""
    if not notes_text:
        return "_Item 8 text unavailable_"

    sections: List[str] = []
    for num in note_numbers:
        pattern = rf"(?:^|\n|\s)(?:Note\s+{num}\s*[\.\-\u2013\u2014:\s][^\n]{{0,120}})"
        matches = list(re.finditer(pattern, notes_text, flags=re.IGNORECASE))
        best_chunk = ""
        for m in matches:
            start = m.start()
            next_pat = rf"(?:\n|\s{{2,}})Note\s+(?:{num + 1}|{num + 2})\s*[\.\-\u2013\u2014:]"
            next_m = re.search(next_pat, notes_text[start + 40:], flags=re.IGNORECASE)
            end = (start + 40 + next_m.start()) if next_m else min(len(notes_text), start + max_chars_per_note)
            chunk = notes_text[start:min(end, start + max_chars_per_note)].strip()
            if len(chunk) > len(best_chunk):
                best_chunk = chunk
        if len(best_chunk) >= 200:
            sections.append(f"### Extracted Note {num}\n\n{best_chunk}")
        else:
            sections.append(f"### Extracted Note {num}\n\n_Not matched as standalone Note {num} header in Item 8._")

    return "\n\n".join(sections)


def _extract_keyword_snippets(
    text: str, keywords: List[str], window: int = 2000, max_hits: int = 2
) -> str:
    """Extract targeted footnote snippets around forensic keywords instead of blind truncation."""
    if not text:
        return "_Not available_"
    snippets: List[str] = []
    lower = text.lower()
    for kw in keywords:
        idx = 0
        hits = 0
        while hits < max_hits:
            pos = lower.find(kw.lower(), idx)
            if pos == -1:
                break
            start = max(0, pos - 250)
            end = min(len(text), pos + window)
            chunk = re.sub(r"\s+", " ", text[start:end]).strip()
            snippets.append(f"- **[{kw}]**: ...{chunk}...")
            idx = end
            hits += 1
    return "\n".join(snippets) if snippets else "_No matching disclosures found._"


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Fetch SEC EDGAR XBRL & targeted footnotes via edgartools")
    parser.add_argument("--ticker", required=True, help="US stock ticker (e.g., AAPL)")
    parser.add_argument("--identity", default=os.environ.get("EDGAR_IDENTITY", ""), help='SEC User-Agent e.g. "Jane Doe jane@example.com"')
    parser.add_argument("--years", type=int, default=4, help="Number of annual 10-K periods to extract")
    parser.add_argument("--out-dir", default=None, help="Output directory (default: workspace/<TICKER>)")
    parser.add_argument("--raw-dir", default="data/raw", help="Immutable raw snapshot directory (default: data/raw)")
    args = parser.parse_args(argv)

    ticker = args.ticker.upper().strip()
    if not args.identity or "@" not in args.identity:
        print(
            'ERROR: SEC EDGAR requires a User-Agent identity ("Name email@domain.com"). '
            "Set EDGAR_IDENTITY env var or pass --identity.",
            file=sys.stderr,
        )
        return 1

    try:
        from edgar import Company, set_identity
    except ImportError:
        print("ERROR: edgartools not installed. Run with: uv run --python 3.12 --with edgartools python3 scripts/fetch_edgar.py ...", file=sys.stderr)
        return 1

    set_identity(args.identity)
    out_dir = Path(args.out_dir) if args.out_dir else Path("workspace") / ticker
    out_dir.mkdir(parents=True, exist_ok=True)
    raw_dir = Path(args.raw_dir)

    try:
        company = data_guard.fetch_with_retry(lambda: Company(ticker))
        cik = str(company.cik).zfill(10)
        company_name = getattr(company, "name", ticker)

        # 1. Fetch structured SEC companyfacts via EntityFacts._facts (edgartools 6.7.0+)
        facts_obj = data_guard.fetch_with_retry(company.get_facts)
        periods = _extract_company_facts_periods(facts_obj, max_years=args.years)

        # 2. Fetch latest 10-K, 10-Q, and recent Form 4 insider trades
        latest_10k = data_guard.fetch_with_retry(lambda: company.get_filings(form="10-K").latest(1))
        latest_10q = data_guard.fetch_with_retry(lambda: company.get_filings(form="10-Q").latest(1))
        recent_form4 = data_guard.fetch_with_retry(lambda: company.get_filings(form="4").head(10))
    except data_guard.NonRetryableFetchError as exc:
        print(f"BLOCKED (exit {data_guard.EXIT_DATA_GATE_BLOCKED}): EDGAR non-retryable fetch error: {data_guard.redact_secrets(str(exc))}", file=sys.stderr)
        return data_guard.EXIT_DATA_GATE_BLOCKED

    extracted_utc = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    excerpts: List[str] = [
        f"# SEC Filing Forensic Excerpts: {company_name} ({ticker})",
        f"- CIK: `{cik}`",
        f"- Extracted UTC: `{datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%SZ')}`",
    ]

    filing_meta: Dict[str, Any] = {}
    if latest_10k is not None:
        filing_meta["latest_10k"] = {
            "filing_date": str(latest_10k.filing_date),
            "accession_no": str(getattr(latest_10k, "accession_no", "")),
            "report_date": str(getattr(latest_10k, "report_date", "")),
        }
        excerpts.append(f"- Latest 10-K: `{latest_10k.filing_date}` (Accession `{filing_meta['latest_10k']['accession_no']}`)")
        try:
            tenk = data_guard.fetch_with_retry(latest_10k.obj)
            mda_10k = _safe_extract_section(
                tenk, latest_10k,
                item_keys=("Item 7", "Item 7.", "ITEM 7"),
                attr_names=("management_discussion", "item7"),
                regex_start=r"Item\s+7\.\s+Management",
                regex_end=r"Item\s+7A\.",
            )
            risk_10k = _safe_extract_section(
                tenk, latest_10k,
                item_keys=("Item 1A", "Item 1A.", "ITEM 1A"),
                attr_names=("risk_factors", "item1a"),
                regex_start=r"Item\s+1A\.\s+Risk\s+Factors",
                regex_end=r"Item\s+1B\.",
            )
            notes_10k = _safe_extract_section(
                tenk, latest_10k,
                item_keys=("Item 8", "Item 8.", "ITEM 8"),
                attr_names=("item8",),
                regex_start=r"Item\s+8\.\s+Financial\s+Statements",
                regex_end=r"Item\s+9\.",
            )
            excerpts.append("\n## Latest 10-K: Full Priority Footnotes (Note 6 / Note 8 / Note 14)")
            excerpts.append(_extract_numbered_notes(notes_10k, note_numbers=(6, 8, 14), max_chars_per_note=8000))

            excerpts.append("\n## Latest 10-K: Targeted Forensic Footnote Snippets (Item 8)")
            excerpts.append(_extract_keyword_snippets(notes_10k, FORENSIC_KEYWORDS, window=2000, max_hits=2))

            excerpts.append("\n## Latest 10-K: MD&A Excerpt (Item 7, first 16,000 chars)")
            excerpts.append(mda_10k[:16000] if mda_10k else "_Unavailable_")

            excerpts.append("\n## Latest 10-K: Risk Factors Excerpt (Item 1A, first 10,000 chars)")
            excerpts.append(risk_10k[:10000] if risk_10k else "_Unavailable_")
        except Exception as exc:
            excerpts.append(f"\n> Warning: could not parse 10-K text sections ({exc})")

    if latest_10q is not None:
        filing_meta["latest_10q"] = {
            "filing_date": str(latest_10q.filing_date),
            "accession_no": str(getattr(latest_10q, "accession_no", "")),
            "report_date": str(getattr(latest_10q, "report_date", "")),
        }
        excerpts.append(f"\n## Latest 10-Q: `{latest_10q.filing_date}`")
        try:
            tenq = data_guard.fetch_with_retry(latest_10q.obj)
            mda_10q = _safe_extract_section(
                tenq, latest_10q,
                item_keys=("Item 2", "Item 2.", "ITEM 2"),
                attr_names=("management_discussion", "item2"),
                regex_start=r"Item\s+2\.\s+Management",
                regex_end=r"Item\s+3\.",
            )
            excerpts.append(mda_10q[:12000] if mda_10q else "_Unavailable_")
        except Exception as exc:
            excerpts.append(f"> Warning: could not parse 10-Q MD&A ({exc})")

    # Form 4 insider transaction summary
    excerpts.append("\n## Recent Form 4 Insider Filings (Top 10)")
    form4_rows: List[Dict[str, Any]] = []
    if recent_form4 is not None:
        for f4 in recent_form4:
            row = {
                "filing_date": str(getattr(f4, "filing_date", "")),
                "accession_no": str(getattr(f4, "accession_no", "")),
            }
            form4_rows.append(row)
            excerpts.append(f"- `{row['filing_date']}` — Accession `{row['accession_no']}`")

    # Determine as_of date for immutable raw snapshot archive
    candidate_dates = [
        _to_iso_date((filing_meta.get("latest_10q") or {}).get("filing_date")),
        _to_iso_date((filing_meta.get("latest_10k") or {}).get("filing_date")),
        _to_iso_date(periods[-1].get("filing_date")) if periods else None,
    ]
    valid_dates = [d for d in candidate_dates if d and len(d) == 10]
    as_of = max(valid_dates) if valid_dates else extracted_utc[:10]

    raw_payload = {
        "meta": {
            "ticker": ticker,
            "company_name": company_name,
            "cik": cik,
            "market": "US",
            "accounting_standard": "US GAAP",
            "sector_module": "non_financial",
            "currency": "USD",
            "extracted_utc": extracted_utc,
            "as_of": as_of,
            "filings": filing_meta,
            "recent_form4": form4_rows,
        },
        "periods": periods,
    }

    raw_text = json.dumps(raw_payload, indent=2)
    raw_bytes = raw_text.encode("utf-8")

    lock_path = raw_dir / as_of / f".edgar_{ticker}.lock"
    with data_guard.acquire_snapshot_lock(lock_path):
        snap_meta = data_guard.save_immutable_snapshot(
            raw_dir=raw_dir,
            as_of=as_of,
            source_name=f"sec_edgar_{ticker}",
            raw_bytes=raw_bytes,
            http_status=200,
            url=f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik}.json",
            headers={"User-Agent": args.identity},
            fetched_utc=extracted_utc,
        )

    raw_path = out_dir / "raw_edgar.json"
    excerpts_path = out_dir / "filing_excerpts.md"
    raw_path.write_text(raw_text, encoding="utf-8")
    excerpts_path.write_text("\n".join(excerpts), encoding="utf-8")

    print(f"OK: Extracted {len(periods)} annual periods for {ticker} ({company_name})")
    print(f"  - {raw_path}")
    print(f"  - {excerpts_path}")
    print(f"  - Raw snapshot SHA-256: {snap_meta['sha256']} ({snap_meta['raw_path']})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
