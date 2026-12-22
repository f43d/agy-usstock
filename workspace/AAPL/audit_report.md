## Verdict
AUDIT_VERDICT: PASS

> This audit uses a deterministic verification script plus a same-family/different-model read-only auditor (Pro lead vs. Flash auditor), not a cross-vendor audit.

## Audit Scope & Summary
- **Target:** `workspace/AAPL/report_v1.md` (Apple Inc., `AAPL`, FY2026 Form 10-K filed `2026-11-03`, market snapshot `2026-12-22T15:14:09Z`).
- **Files Inspected:** `workspace/AAPL/report_v1.md`, `workspace/AAPL/number_check.md`, `workspace/AAPL/verified_metrics.json`, `workspace/AAPL/raw_edgar.json`, `workspace/AAPL/filing_excerpts.md`, `workspace/AAPL/market_context.json`, `workspace/AAPL/market_context.md`, `workspace/AAPL/forensic_findings.md`, `.agents/rules/us-iron-rules.md`, `.agents/skills/us-stock-analysis/references/us-report-blueprint.md`, `.agents/skills/us-stock-analysis/references/us-sector-matrix.md`.
- **Unmatched Figure Reconciliation (`number_check.md`):** All **92** `UNMATCHED` figures in `number_check.md` were traced line-by-line and verified directly against `raw_edgar.json` (e.g., `intangible_assets`, `rd_expense`, `inventory`, `accounts_receivable`, `long_term_debt`, `short_term_debt`, `current_assets`, `current_liabilities`), `filing_excerpts.md` (10-K Item 7 segment/category/GM tables, p. 27 debt/lease obligations, Item 8 BS/CFS/Equity/Lease/Note 2 figures), `verified_metrics.json` (`meta.recent_form4`, `ebitda`), and `market_context.md` (Q4 FY26 results, Q1 FY27 guidance, `$7.5B` Form 8-K debt offering, `$8.5B` Micron commitment, `$250–$425` Street target range). Zero hallucinated or unsourced figures found.
- **Six Iron Rules & 8-Section Blueprint:**
  1. **Zero Mental Math:** All ratios, YoY growth rates, Piotroski (`9/9`), Beneish (`-2.53`), Sloan (`-3.38%`), ROIC/WACC (`88.41%` vs. `9.52%`), and Reverse DCF (`28.63%` ex-SBC / `25.70%` reported) match `verified_metrics.json`.
  2. **Zero Unsourced Numbers:** Undisclosed items (FY26 `interest_coverage_x`, exact FY26 IEEPA tariff refund dollar sum, Note 6 Intangibles, Note 8 Tax reconciliation, Note 14 segment EBIT margins, p. 34 `Vendor non-trade receivables` balance, Years 2–3+ debt maturity ladder, non-current finance lease liability, and Manufacturing Purchase Obligations) are explicitly labeled `"Not disclosed"` / `"Not disclosed in filing_excerpts.md"`.
  3. **SBC as Real Economic Expense:** Properly reports `True FCF (FCF − SBC)` (`$122,267.0M`), `SBC % of Revenue` (`2.88%`), `SBC % of OCF` (`9.5%`), RSU net-share-settlement tax withholdings (`$6,793M`), and net share count reduction (`-1.9%` YoY).
  4. **Anomaly ≠ Fraud:** All 5 red flags in Section 5 strictly follow the 4-part discipline (`Observed Fact → Accounting/Business Mechanism → Benign vs. Bearish Explanation → Next-Quarter Verification Metric`) without accusing fraud.
  5. **Sector-Aware Calibration:** Correctly routed to `non_financial` (Consumer Hardware + Asset-Light Ecosystem/Services hybrid).
  6. **Security, Disclosure & Blueprint:** Zero leaked emails/credentials; YAML front matter + all 8 blueprint sections + mandatory audit disclosure + educational disclaimer are present.

## BLOCKER List
None

## WARNING
- **FRED `DGS10` Fallback Risk-Free Rate (`4.25%` vs. `5.02%` Live Yield):** Because FRED `DGS10` timed out during `fetch_us_market.py`, `verified_metrics.json` deterministically computes WACC (`9.52%`), `FCF_ex_SBC` yield spread (`-1.80 pp`), and Reverse DCF (`28.63%`) using the `4.25%` fallback rate, whereas `market_context.md` notes the live 10Y Treasury closed at `5.02%` on `2026-12-21` (`+77 bps` higher). The report transparently flags this in Sections 1, 7, and 8 and refrains from manual mental-math recalculation; prior to external publication, re-running `verify_us_financials.py` with a live/verified 10Y yield would tighten WACC and Reverse DCF precision.
- **Pending Full-10-K Footnote Truncations:** As explicitly logged in Section 8 (L255) and `forensic_findings.md` §6, `filing_excerpts.md` truncated before Note 6 (*Intangible Assets* counterparty/amortization table), Note 8 (*Income Taxes* rate reconciliation), Note 14 segment operating income margins, exact p. 34 `Vendor non-trade receivables` balance, Years 2–3+ debt maturity ladder, non-current finance lease liability, and Item 7 *Manufacturing Purchase Obligations*. All are properly disclosed as outside the excerpt window rather than estimated, and should be pulled directly from EDGAR before external distribution.

## NOTE
- **Section 6 Peer Table Columns vs. Blueprint:** `us-report-blueprint.md` §6 lists `(Forward P/E, EV/EBITDA, EV/EBIT, FCF Yield, Operating Margin, Revenue Growth)` for the peer matrix. `report_v1.md` Section 6 includes `Trailing P/E`, `Forward P/E`, `EV/EBITDA`, `EV/Revenue`, `P/B`, `Op. Margin`, `Rev. Growth`, and `1Y Return`, omitting peer `EV/EBIT` and `FCF Yield` columns because `market_context.json` does not supply those peer fields (and AAPL's own `EV/EBIT` `31.68x` and `FCF Yield` `2.73%` / `2.45%` appear in Section 7). Omitting unprovided peer fields avoids violating Iron Rules #1/#2.
- **Heuristic False-Positive Pairings in `number_check.md`:** In `number_check.md`'s automated `Verified Matches` table, 6 figures were coincidentally matched by the regex script to unrelated JSON keys within `0.01` tolerance: L22 `-1.80 pp` (matched to `beneish_m_score.threshold -1.78` instead of `fcf_ex_sbc_yield_vs_10y_pp -1.8`), L100 `$123,301` Services revenue (matched to `FY2024 operating_income 123216.0` instead of `filing_excerpts.md` L116), L106 `$158.1B` Q1 FY27 guidance high end (matched to `FY2026 operating_income 158.063` instead of `market_context.md` L66), L127 `0.95x` (matched to `DSRI 0.957` instead of `FY2023 capex_to_da_x 0.95`), L127 `1.09x` (matched to `beta_used 1.07` instead of `FY2025 capex_to_da_x 1.09`), and L134 `$1.06` dividend (matched to `beta_used 1.07` instead of `filing_excerpts.md` L7). Independent verification confirms all 6 figures in `report_v1.md` are 100% accurate against their true primary sources.
- **Revenue Growth Basis Transparency:** Section 6 L206 cleanly distinguishes `yfinance` trailing revenue growth (`11.7%`) used in the peer table from audited FY2026 annual revenue growth (`15.06%`).

## Numerical Verification Table
| # | Report Metric & Basis | Verified Value | Source File / Field | Status (PASS/FAIL) |
|---:|---|---:|---|---|
| 1 | Current Share Price (`2026-12-22`) | `$343.07` | `verified_metrics.json` `valuation_and_reverse_dcf.price_usd` / `market_context.json` | PASS |
| 2 | 52-Week Price Range | `$243.42 – $360.83` | `market_context.json` `target.fifty_two_week_low` / `high` | PASS |
| 3 | Market Capitalization (`$B`) | `$4,985.556B` | `verified_metrics.json` `valuation_and_reverse_dcf.market_cap_usd_b` | PASS |
| 4 | Enterprise Value (`$B`) | `$5,007.909B` | `verified_metrics.json` `valuation_and_reverse_dcf.enterprise_value_usd_b` | PASS |
| 5 | FY2026 Revenue & YoY Growth | `$478,834.0M` (`+15.06%`) | `verified_metrics.json` `periods[3].scale_usd_m.revenue`, `latest_yoy_growth` | PASS |
| 6 | FY2026 Gross Profit & Gross Margin | `$233,602.0M` (`48.79%`) | `verified_metrics.json` `periods[3].scale_usd_m.gross_profit`, `gross_margin_pct` | PASS |
| 7 | FY2026 Operating Income (EBIT) & Margin | `$158,063.0M` (`33.01%`, `+18.8%`) | `verified_metrics.json` `periods[3].scale_usd_m.operating_income`, `operating_margin_pct` | PASS |
| 8 | FY2026 EBITDA | `$171,486.0M` (`$171.486B`) | `verified_metrics.json` `periods[3].scale_usd_m.ebitda` | PASS |
| 9 | FY2026 Net Income & Net Margin | `$132,175.0M` (`27.6%`, `+18.0%`) | `verified_metrics.json` `periods[3].scale_usd_m.net_income`, `net_margin_pct` | PASS |
| 10 | FY2026 Effective Tax Rate | `16.99%` | `verified_metrics.json` `periods[3].margins_and_quality_pct.effective_tax_rate_pct` | PASS |
| 11 | FY2026 Operating Cash Flow (OCF) | `$145,097.0M` (`+30.15%`) | `verified_metrics.json` `periods[3].scale_usd_m.ocf`, `ocf_yoy_pct` | PASS |
| 12 | FY2026 CapEx & CapEx / D&A | `$9,041.0M` (`0.67x`) | `verified_metrics.json` `periods[3].scale_usd_m.capex`, `capex_to_da_x` | PASS |
| 13 | FY2026 Reported FCF & Margin | `$136,056.0M` (`28.41%`) | `verified_metrics.json` `periods[3].scale_usd_m.fcf_reported`, `fcf_reported_margin_pct` | PASS |
| 14 | FY2026 SBC Expense, % Rev, % OCF | `$13,789.0M` (`2.88%` / `9.5%`) | `verified_metrics.json` `periods[3].scale_usd_m.sbc`, `sbc_pct_of_rev`, `sbc_pct_of_ocf` | PASS |
| 15 | FY2026 True FCF (`FCF − SBC`) & Margin | `$122,267.0M` (`+42.33%`, `25.53%`) | `verified_metrics.json` `periods[3].scale_usd_m.fcf_ex_sbc`, `fcf_ex_sbc_margin_pct` | PASS |
| 16 | FY2026 True FCF Conversion (`FCF ex-SBC / NI`) | `92.5%` | `verified_metrics.json` `periods[3].margins_and_quality_pct.fcf_ex_sbc_conversion_pct` | PASS |
| 17 | FY2026 Diluted Shares & YoY Change | `14,720.31M` (`-1.9%` YoY) | `verified_metrics.json` `periods[3].leverage_and_efficiency.diluted_shares_m` | PASS |
| 18 | FY2026 Piotroski F-Score | `9 / 9` (`Strong (7-9)`) | `verified_metrics.json` `empirical_scores.piotroski_f_score` | PASS |
| 19 | FY2026 Beneish M-Score | `-2.53` (`NORMAL` vs. `-1.78`) | `verified_metrics.json` `empirical_scores.beneish_m_score` | PASS |
| 20 | FY2026 Sloan Accruals Ratio | `-3.38%` (`NORMAL`) | `verified_metrics.json` `empirical_scores.sloan_accruals_pct` | PASS |
| 21 | FY2026 Gross Profitability (Novy-Marx) | `57.74%` | `verified_metrics.json` `periods[3].margins_and_quality_pct.gross_profitability_novy_marx_pct` | PASS |
| 22 | FY2026 ROIC, ROIIC, WACC & Spread | `88.41%` / `103.89%` / `9.52%` / `+78.89 pp` | `verified_metrics.json` `roic_pct`, `roiic_pct`, `wacc_pct`, `roic_minus_wacc_spread_pp` | PASS |
| 23 | Reverse DCF 5Y Implied CAGR (Ex-SBC / Reported) | `28.63%` / `25.70%` | `verified_metrics.json` `valuation_and_reverse_dcf.reverse_dcf` | PASS |
| 24 | EV / FCF (Ex-SBC) & Yield vs. 10Y (`4.25%`) | `40.96x` / `2.45%` (`-1.80 pp`) | `verified_metrics.json` `valuation_and_reverse_dcf.multiples` | PASS |
| 25 | FY2026 Total Debt incl. Leases & Net Debt | `$93,023.0M` / `$36,301.0M` (`0.21x`) | `verified_metrics.json` `periods[3].scale_usd_m.total_debt_incl_lease`, `net_debt`, `net_debt_to_ebitda` | PASS |
| 26 | FY2026 Working Capital (`DSO / DIO / DPO / CCC`) | `33.4 / 21.6 / 122.4 / -67.4` days | `verified_metrics.json` `periods[3].leverage_and_efficiency` | PASS |
| 27 | FY2026 Intangible Assets (XBRL vs. BS Non-Current) | `$25,700.0M` / `$20,278M` | `raw_edgar.json` `balance_sheet.intangible_assets` / `filing_excerpts.md` L13 | PASS |
| 28 | FY2026 Ending Inventory & OCF Cash Drag | `$14,541.0M` / `$(8,905)M` | `raw_edgar.json` `balance_sheet.inventory` / `filing_excerpts.md` L8 | PASS |
| 29 | FY2026 iPhone & Services Net Sales (`10-K`) | `$254,098M` (`+21%`) / `$123,301M` (`+13%`) | `filing_excerpts.md` L112, L116 | PASS |
| 30 | FY2026 Products & Services Gross Margin (`10-K`) | `39.3%` (`$139,659M`) / `76.2%` (`$93,943M`) | `filing_excerpts.md` L149–155 | PASS |
| 31 | FY2026 Variable Lease Costs (Off-Balance-Sheet) | `$17.7B` (vs. `$16.1B` FY25, `$13.8B` FY24) | `filing_excerpts.md` L12 | PASS |
| 32 | Post-Filing 8-K Notes & Form 4 COO Sale | `$7.5B` notes / `$19,215,900.0` (`55,000` sh) | `market_context.md` L69 / `verified_metrics.json` `meta.recent_form4[4]` | PASS |
| 33 | AAPL vs. Peers Forward P/E & EV/EBITDA | AAPL `32.45x / 29.20x` (100th %ile) | `market_context.json` `target` & `peers[*]` | PASS |

AUDIT_VERDICT: PASS
