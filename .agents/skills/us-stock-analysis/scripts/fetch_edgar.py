#!/usr/bin/env python3
"""
SEC EDGAR XBRL + Targeted Footnote & Form 4 Extractor (via edgartools)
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
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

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
        "ShortTermBorrowings",
        "CommercialPaper",
        "LongTermDebtCurrent",
        "DebtCurrent",
    ],
    "current_liabilities": ["LiabilitiesCurrent"],
    "long_term_debt": [
        "LongTermDebtNoncurrent",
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


def _extract_company_facts_periods(
    facts_json: Dict[str, Any], max_years: int = 4
) -> List[Dict[str, Any]]:
    """Extract annual (10-K) periods from SEC companyfacts JSON with exact filing_date."""
    us_gaap = facts_json.get("facts", {}).get("us-gaap", {})
    period_buckets: Dict[str, Dict[str, Any]] = {}

    for field, concepts in CONCEPT_MAP.items():
        for concept in concepts:
            cdata = us_gaap.get(concept)
            if not cdata:
                continue
            units = cdata.get("units", {})
            unit_key = "shares" if field == "diluted_shares" else "USD"
            entries = units.get(unit_key, [])
            if not entries:
                continue

            found_any = False
            for row in entries:
                form = row.get("form", "")
                if form not in ("10-K", "10-K/A"):
                    continue
                end_date = row.get("end")
                filed = row.get("filed")
                val = row.get("val")
                if not end_date or val is None:
                    continue

                # For flow metrics, require full-year duration (~330–385 days)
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
                # Keep the earliest original 10-K filing_date for PIT integrity, or latest value for end_date
                if filed and (not bucket["filing_date"] or filed < bucket["filing_date"]):
                    bucket["filing_date"] = filed

                sec = _section_for_field(field)
                # Prefer the latest reported value for the same period_end if already matched by same concept
                if field not in bucket[sec]:
                    bucket[sec][field] = float(val)
                    bucket["xbrl_tags_used"][field] = concept
                    found_any = True
            if found_any:
                break

    # Derive gross_profit if missing
    for b in period_buckets.values():
        inc = b["income_statement"]
        if "gross_profit" not in inc and "revenue" in inc and "cost_of_revenue" in inc:
            inc["gross_profit"] = inc["revenue"] - inc["cost_of_revenue"]
        # Derive total_liabilities if missing but total_assets & total_equity present
        bs = b["balance_sheet"]
        if "total_liabilities" not in bs and "total_assets" in bs and "total_equity" in bs:
            bs["total_liabilities"] = bs["total_assets"] - bs["total_equity"]

    # Sort chronologically and keep most recent max_years with revenue/assets
    valid = [
        b
        for b in period_buckets.values()
        if b["balance_sheet"].get("total_assets") is not None
        or b["income_statement"].get("revenue") is not None
    ]
    valid.sort(key=lambda x: x["period_end"])
    return valid[-max_years:]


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


def _extract_keyword_snippets(text: str, keywords: List[str], window: int = 1200, max_hits: int = 2) -> str:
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
            start = max(0, pos - 200)
            end = min(len(text), pos + window)
            chunk = re.sub(r"\s+", " ", text[start:end]).strip()
            snippets.append(f"- **[{kw}]**: ...{chunk}...")
            idx = end
            hits += 1
    return "\n".join(snippets) if snippets else "_No matching disclosures found._"


def main() -> int:
    parser = argparse.ArgumentParser(description="Fetch SEC EDGAR XBRL & targeted footnotes via edgartools")
    parser.add_argument("--ticker", required=True, help="US stock ticker (e.g., AAPL)")
    parser.add_argument("--identity", default=os.environ.get("EDGAR_IDENTITY", ""), help='SEC User-Agent e.g. "Jane Doe jane@example.com"')
    parser.add_argument("--years", type=int, default=4, help="Number of annual 10-K periods to extract")
    parser.add_argument("--out-dir", default=None, help="Output directory (default: workspace/<TICKER>)")
    args = parser.parse_args()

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

    company = Company(ticker)
    cik = str(company.cik).zfill(10)
    company_name = getattr(company, "name", ticker)

    # 1. Fetch structured SEC companyfacts for reliable multi-year XBRL
    facts_obj = company.get_facts()
    facts_json = facts_obj.to_json() if hasattr(facts_obj, "to_json") else getattr(facts_obj, "_data", {})
    if isinstance(facts_json, str):
        facts_json = json.loads(facts_json)

    periods = _extract_company_facts_periods(facts_json, max_years=args.years)

    # 2. Fetch latest 10-K, 10-Q, and recent Form 4 insider trades
    latest_10k = company.get_filings(form="10-K").latest(1)
    latest_10q = company.get_filings(form="10-Q").latest(1)
    recent_form4 = company.get_filings(form="4").head(10)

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
            tenk = latest_10k.obj()
            mda_10k = str(tenk["Item 7"]) if "Item 7" in tenk else ""
            risk_10k = str(tenk["Item 1A"]) if "Item 1A" in tenk else ""
            notes_10k = str(tenk["Item 8"]) if "Item 8" in tenk else ""
            excerpts.append("\n## Latest 10-K: Targeted Forensic Footnote Snippets (Item 8)")
            excerpts.append(
                _extract_keyword_snippets(
                    notes_10k,
                    [
                        "stock-based compensation",
                        "share-based compensation",
                        "maturities of debt",
                        "operating lease",
                        "segment information",
                        "remaining performance obligations",
                    ],
                )
            )
            excerpts.append("\n## Latest 10-K: MD&A Excerpt (Item 7, first 12,000 chars)")
            excerpts.append(mda_10k[:12000] if mda_10k else "_Unavailable_")
            excerpts.append("\n## Latest 10-K: Risk Factors Excerpt (Item 1A, first 8,000 chars)")
            excerpts.append(risk_10k[:8000] if risk_10k else "_Unavailable_")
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
            tenq = latest_10q.obj()
            mda_10q = str(tenq["Item 2"]) if "Item 2" in tenq else ""
            excerpts.append(mda_10q[:10000] if mda_10q else "_Unavailable_")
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

    raw_payload = {
        "meta": {
            "ticker": ticker,
            "company_name": company_name,
            "cik": cik,
            "market": "US",
            "accounting_standard": "US GAAP",
            "sector_module": "non_financial",
            "currency": "USD",
            "extracted_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "filings": filing_meta,
            "recent_form4": form4_rows,
        },
        "periods": periods,
    }

    raw_path = out_dir / "raw_edgar.json"
    excerpts_path = out_dir / "filing_excerpts.md"
    raw_path.write_text(json.dumps(raw_payload, indent=2), encoding="utf-8")
    excerpts_path.write_text("\n".join(excerpts), encoding="utf-8")

    print(f"OK: Extracted {len(periods)} annual periods for {ticker} ({company_name})")
    print(f"  - {raw_path}")
    print(f"  - {excerpts_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
