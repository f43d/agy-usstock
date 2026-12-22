# US GAAP Forensic & Fundamental Audit — Apple Inc. (AAPL)

- **Issuer / CIK**: Apple Inc. (`AAPL`) | CIK `0000320193`
- **Accounting Standard / Sector Module**: `US GAAP` | `non_financial` (Hardware/Consumer + Asset-Light Ecosystem/Services hybrid per `us-sector-matrix.md` §§1–2)
- **Primary Filings Audited**:
  - **FY2026 Form 10-K** (period ended `2026-09-26`, filed `2026-11-03`, Accession `0000320193-26-000026`)
  - **Q3 FY2026 Form 10-Q** (period ended `2026-06-27`, filed `2026-07-31`, Accession `0000320193-26-000020`)
  - **Prior 10-Ks** (via `verified_metrics.json` / `raw_edgar.json`): FY2025 (filed `2025-10-31`), FY2024 (filed `2024-11-01`), FY2023 (filed `2023-11-03`)
  - **Recent Form 4 Filings**: 10 filings from `2026-11-05` to `2026-12-17` (`raw_edgar.json`, `meta.recent_form4`)
- **Single Source of Truth**: `workspace/AAPL/verified_metrics.json` (Identity Gate: **`PASS`** for FY2023–FY2026; `diff_usd: 0.0` on both Balance Sheet Identity and Cash Flow Reconciliation in every period), corroborated by `workspace/AAPL/raw_edgar.json` and `workspace/AAPL/filing_excerpts.md`.
- **Audit Scope Notice (Zero Unsourced Numbers)**: Where targeted footnotes were outside the extraction window of `filing_excerpts.md` (specifically Note 6 *Intangible Assets*, Note 8 *Income Taxes*, Note 9/10 *Debt maturity ladder*, Note 11 *Commitments & Contingencies*, Item 7 *Manufacturing Purchase Obligations*, and full Item 1A legal/Google TAC risk disclosures), those gaps are explicitly marked `"Not disclosed in filing_excerpts.md"` and flagged for direct 10-K lookup prior to external publication. No ratios, sums, differences, or CAGR values have been computed manually outside `verified_metrics.json`.

---

## Executive Summary

Apple's FY2026 financial profile scores at the top of quantitative earnings-quality screens: **Piotroski F-Score `9/9` ("Strong (7-9)")**, **Beneish M-Score `-2.53` (`NORMAL`, well below `-1.78`)**, **Sloan Accruals Ratio `-3.38%` (`NORMAL`, negative = cash-backed)**, **`ROIC` `88.41%`**, **`ROIIC` `103.89%`**, and **True FCF (`FCF − SBC`) of `$122,267.0M`** (`+42.33%` YoY; `25.53%` margin). Unlike FY2024–FY2025, FY2026 capital returns (`$86,390.0M` buybacks; `$15,721.0M` dividends paid) sit comfortably inside True FCF, and Retained Earnings returned to positive territory (`$13,700M` vs. accumulated deficit `$(14,264)M` in FY2025).

Beneath the headline strength, however, forensic inspection uncovers **seven notable anomalies / disclosure gaps** requiring scrutiny before extrapolating FY2026 margins and cash conversion into FY2027:
1. **Intangible Assets Doubling + CapEx Drop (`0.67x` D&A) + Variable Leases/R&D AI Surge**: XBRL `IntangibleAssetsNetExcludingGoodwill` surged from `$13,301.0M` (FY25) to `$25,700.0M` (FY26) (non-current BS line: `$11,093M` → `$20,278M`) while CapEx dropped from `$12,715.0M` to `$9,041.0M`, `Other current and non-current assets` OCF outflow jumped to `$(21,117)M`, and off-balance-sheet variable lease costs hit `$17.7B`. Note 6 is missing from `filing_excerpts.md`.
2. **Inventory Surge (`DIO`: `9.4` → `21.6` days)**: Ending inventory rose from `$5,718.0M` to `$14,541.0M` (`$(8,905)M` OCF drag) amid component constraints (DRAM/NAND) and expanded Q4 launches (`iPhone Duo`, `iPhone 18 Pro`).
3. **Excluded `Vendor Non-Trade Receivables` & Negative CCC Reliance**: `DSO` (`33.4` days) and Beneish `DSRI` (`0.957`) capture trade AR (`$43,817.0M`) only and exclude vendor non-trade receivables (`$(6,716)M` OCF outflow in FY26).
4. **Undisclosed IEEPA Tariff Refunds in Products Gross Margin (`39.3%`)**: Following the Feb 20, 2026 Supreme Court ruling, Apple booked tariff refunds directly as a reduction of products cost of sales without disclosing the dollar amount in the extracted MD&A.
5. **Concentration & Services Mix Durability**: Growth hinged heavily on `iPhone` (`+21%`) and a `Greater China` rebound (`+28%`, aided by RMB strength and lower China Services mix), while `iPad` and `Wearables` were flat (`—%`).
6. **Tax Rate Volatility & Missing `InterestExpense`**: Effective tax rate swung from `14.72%` (FY23) → `24.09%` (FY24) → `15.61%` (FY25) → `16.99%` (FY26); standalone `InterestExpense` ceased after FY2023.
7. **One-Sided Form 4 Insider Selling Cluster (Nov–Dec 2026)**: 10 of 10 recent filings are Code `S` sales (zero Code `P` purchases), including COO (`55,000` shares) and Director Arthur D Levinson (`36,792` shares).

---

## 1. Earnings & Accounting Quality

### 1.1 Piotroski F-Score: `9 / 9` — Strong (`7–9`)
Source: `verified_metrics.json` (`empirical_scores.piotroski_f_score`), comparing FY2026 vs. FY2025 (formulas verified in `scripts/verify_us_financials.py`).

| Signal | Result | Underlying Sourced Inputs (`verified_metrics.json` / `raw_edgar.json`) | Forensic Interpretation |
| :--- | :---: | :--- | :--- |
| `F1_positive_roa` | **1** | FY26 NI `$132,175.0M` > `0`; Total Assets `$404,548.0M` | Strongly profitable asset base. |
| `F2_positive_ocf` | **1** | FY26 OCF `$145,097.0M` > `0` | Robust operating cash generation. |
| `F3_roa_improving` | **1** | FY26 NI `+18.0%` YoY vs. Assets `$359,241.0M` (FY25) → `$404,548.0M` (FY26) | Net income outpaced asset expansion (ROA improved YoY). |
| `F4_accrual_quality_ocf_gt_ni` | **1** | FY26 OCF `$145,097.0M` > NI `$132,175.0M` | Earnings backed by cash (see Sloan Accruals `-3.38%`). |
| `F5_lower_leverage` | **1** | Non-current `long_term_debt`: `$78,328.0M` (FY25) → `$68,208.0M` (FY26) on higher Total Assets | Active term-debt paydown (`$(12,396)M` repaid, zero issued). |
| `F6_higher_current_ratio` | **1** | `current_ratio`: `0.89` (FY25) → `1.02` (FY26) | Short-term liquidity crossed above `1.0x`. |
| `F7_no_share_dilution` | **1** | `diluted_shares_yoy_pct`: `-1.9%` (`15,004.7M` → `14,720.31M`) | Net shrink exceeds F7 `≤ +0.5%` threshold. |
| `F8_higher_gross_margin` | **1** | `gross_margin_pct`: `46.91%` (FY25) → `48.79%` (FY26) | *Caveat*: aided by undisclosed IEEPA tariff refunds (see RF-4). |
| `F9_higher_asset_turnover` | **1** | FY26 Revenue `+15.06%` YoY vs. Total Assets `$359,241.0M` → `$404,548.0M` | Revenue growth outpaced balance sheet growth. |
| **Total Score** | **`9 / 9`** | `band: "Strong (7-9)"` | Unanimous pass across profitability, leverage/liquidity, and efficiency. |

### 1.2 Beneish M-Score: `-2.53` (`NORMAL` vs. `-1.78` Threshold)
Source: `verified_metrics.json` (`empirical_scores.beneish_m_score`), FY2026 vs. FY2025. A score `> -1.78` flags elevated earnings-manipulation risk; Apple sits comfortably in the `NORMAL` zone.

| Component | FY2026 Value | Direction vs. `1.0` Baseline | Forensic Mechanism & Caveat |
| :--- | :---: | :--- | :--- |
| **`DSRI`** (Days Sales in Receivables Index) | `0.957` | `< 1.0` (benign) | Trade AR (`$39,777.0M` → `$43,817.0M`) grew slower than revenue (`+15.06%`). **Caveat**: excludes `Vendor non-trade receivables` (`$(6,716)M` OCF outflow in FY26; see RF-3). |
| **`GMI`** (Gross Margin Index) | `0.961` | `< 1.0` (benign) | Prior-year GM (`46.91%`) below current GM (`48.79%`). **Caveat**: reflects episodic IEEPA tariff refunds in Products cost of sales (see RF-4). |
| **`AQI`** (Asset Quality Index) | `0.982` | `< 1.0` (benign) | Formula uses `1 − (CA + PPE) / TA`. **Forensic nuance**: masks the near-doubling of non-current `Intangible assets, net` (`$11,093M` → `$20,278M`) because `Current Assets` jumped sharply (`$147,957.0M` → `$173,857.0M`) and `PP&E` grew (`$49,834.0M` → `$52,084.0M`). |
| **`SGI`** (Sales Growth Index) | `1.151` | `> 1.0` (watch) | Tracks `+15.06%` YoY revenue surge — the single upward component pushing M-Score closer to `-1.78` (growth-pressure proxy, not manipulation itself). |
| **`DEPI`** (Depreciation Index) | `0.928` | `< 1.0` (conservative) | D&A rose (`$11,698.0M` → `$13,423.0M`) faster than `D&A + PP&E`, indicating **faster** depreciation/amortization rather than aggressive useful-life extension (consistent with amortizing newly added intangibles or shorter-lived AI equipment). |
| **`SGAI`** (SG&A Expenses Index) | `0.938` | `< 1.0` (benign) | SG&A% declined (`6.63%` → `6.22%`). **Caveat**: Beneish excludes **R&D**, which jumped **`32%`** (`$34,550.0M` → `$45,765.0M`; `8.3%` → `9.56%` of revenue). |
| **`LVGI`** (Leverage Index) | `0.91` | `< 1.0` (benign) | Total Liabilities / Total Assets declined as term debt & commercial paper fell and Retained Earnings turned positive. |
| **`TATA`** (Total Accruals to Total Assets) | `-0.0319` | Negative (strong) | `(NI − OCF) / TA`; strongly negative because OCF (`$145,097.0M`) materially exceeded Net Income (`$132,175.0M`). Primary downward anchor on M-Score. |
| **Composite M-Score** | **`-2.53`** | Below `-1.78` (`NORMAL`) | Low statistical manipulation flag, though note AQI/DSRI/GMI caveats above. |

### 1.3 Sloan Accruals Ratio: `-3.38%` (`NORMAL`)
Source: `verified_metrics.json` (`empirical_scores.sloan_accruals_pct: -3.38`, `sloan_accruals_flag: "NORMAL"`), computed as `(Net Income − OCF) / Average Total Assets`.
- Benchmark (`us-sector-matrix.md` §2): flag if `> +5%` (high accruals / low cash conversion); industry convention also monitors `±5%` magnitude.
- FY2026's **`-3.38%`** is comfortably negative and within `±5%`, reflecting high cash-backed earnings — primarily supported by non-cash add-backs (`D&A` `$13,423M`, `SBC` `$13,789M`) and working-capital inflows from `Accounts payable` (`+$12,171M`) and `Other current and non-current liabilities` (`+$13,703M`), which more than offset cash outflows from `Other current and non-current assets` (`$(21,117)M`), `Inventories` (`$(8,905)M`), `Vendor non-trade receivables` (`$(6,716)M`), and `Accounts receivable, net` (`$(3,994)M`) (`filing_excerpts.md`, 2026 Form 10-K, Item 8, p. 35).

### 1.4 GAAP vs. Non-GAAP Bridge & One-Time Items Audit
- **Strict US GAAP Reporting**: Across the extracted FY2026 Form 10-K Item 7 MD&A and Item 8 Consolidated Statements of Operations (`filing_excerpts.md`, pp. 24–27, 32), **Apple reports strictly on a US GAAP basis** with **zero Non-GAAP EPS or Non-GAAP operating income bridges** (no recurring "one-time" restructuring or M&A adjustments stripped out of GAAP earnings). Accordingly, the `us-sector-matrix.md` §1 GAAP vs. Non-GAAP operating margin gap red flag (`> 500 bps`) is **not applicable / not triggered** (no Non-GAAP bridge disclosed).
- **Embedded Episodic / Non-Recurring Items Inside GAAP** (analyst must track even without a Non-GAAP table):
  1. **FY2024 EU State Aid Decision (Income Tax)**: Effective tax rate spiked to **`24.09%`** (`tax_expense: $29,749.0M`, `FY2024` in `verified_metrics.json`; MD&A rounds to `24.1%`), depressing FY2024 Net Income to `$93,736.0M` despite EBIT growing from `$114,301.0M` (FY23) to `$123,216.0M` (FY24). FY2026 MD&A (p. 27) explicitly cites *"the tax impact from foreign currency revaluations in the first quarter of 2025 related to the State Aid Decision"* as a comparability factor between FY2025 (`15.61%` ETR) and FY2026 (`16.99%` ETR). Exact State Aid dollar charge in FY2024 / Note 8 detail: `"Not disclosed in filing_excerpts.md"`.
  2. **FY2026 IEEPA Tariff Refunds (Products COGS)**: Following the Feb 20, 2026 U.S. Supreme Court ruling striking down certain IEEPA tariffs, Apple *"recognized any refunds received as a reduction of products cost of sales"* (`filing_excerpts.md`, Item 7, pp. 24, 26). Exact refund dollar amount: `"Not disclosed in filing_excerpts.md"`. This acts as a *favorable* episodic distortion inside GAAP Gross Profit and Operating Income.
  3. **Other Income/(Expense), Net**: Swung from `$269M` (FY24) to `$(321)M` (FY25) to **`$1,174M`** (FY26) (`filing_excerpts.md`, Item 8, p. 32) — immaterial relative to `$159,237.0M` pretax income.
  4. **SBC Expense Classification**: GAAP operating expenses and gross margin **already include** SBC expense (`$13,789.0M` in FY26); Apple does not exclude SBC from a headline Non-GAAP EPS metric.

---

## 2. True Cash Generation & SBC Dilution

### 2.1 Four-Year Cash Conversion Waterfall (`FY2023–FY2026`, `$M` except `%` / `x`)
Source: `verified_metrics.json` (`periods[*].scale_usd_m`, `margins_and_quality_pct`, `leverage_and_efficiency`) and `raw_edgar.json` (`depreciation_amortization`).

| Metric | FY2023 | FY2024 | FY2025 | FY2026 | FY26 YoY (`verified_metrics.json`) |
| :--- | ---: | ---: | ---: | ---: | ---: |
| **Operating Cash Flow (OCF)** | `$110,543.0` | `$118,254.0` | `$111,482.0` | `$145,097.0` | `+30.15%` |
| Less: **CapEx** (`PaymentsToAcquirePP&E`) | `$10,959.0` | `$9,447.0` | `$12,715.0` | `$9,041.0` | — |
| **= Reported FCF** | `$99,584.0` | `$108,807.0` | `$98,767.0` | `$136,056.0` | — |
| Less: **SBC Expense** | `$10,833.0` | `$11,688.0` | `$12,863.0` | `$13,789.0` | — |
| **= True FCF (`FCF − SBC`)** | **`$88,751.0`** | **`$97,119.0`** | **`$85,904.0`** | **`$122,267.0`** | **`+42.33%`** |
| Net Income (for reference) | `$96,995.0` | `$93,736.0` | `$112,010.0` | `$132,175.0` | `+18.0%` |
| Reported FCF Margin (%) | `25.98%` | `27.83%` | `23.73%` | `28.41%` | — |
| **True FCF (`FCF − SBC`) Margin (%)** | **`23.16%`** | **`24.84%`** | **`20.64%`** | **`25.53%`** | — |
| **True FCF Conversion (`FCF ex-SBC / NI`)** | `91.5%` | `103.61%` | `76.69%` | `92.5%` | — |
| **SBC % of Revenue** | `2.83%` | `2.99%` | `3.09%` | `2.88%` | — |
| **SBC % of OCF** (flag if `> 15%`) | `9.8%` | `9.88%` | `11.54%` | **`9.5%`** | `sbc_ocf_red_flag: false` |
| Depreciation & Amortization (`raw_edgar.json`) | `$11,519.0` | `$11,445.0` | `$11,698.0` | `$13,423.0` | — |
| **CapEx / D&A (`x`)** | `0.95x` | `0.83x` | `1.09x` | **`0.67x`** | — |

*(Note: FY2025 True FCF conversion dipped to `76.69%` on lower OCF, elevated CapEx of `$12,715.0M`, and `$(11,076)M` outflow in `Other current and non-current liabilities`; FY2026 rebounded to `92.5%`.)*

### 2.2 SBC Burden, RSU Net Share Settlement & Net Share Count Reduction
- **SBC Discipline (`us-sector-matrix.md` §1)**: At **`2.88%` of Revenue** and **`9.5%` of OCF** in FY2026, Apple remains well below the **`15%` `SBC / OCF` red-flag threshold** in all four years (`9.8%` FY23, `9.88%` FY24, `11.54%` FY25, `9.5%` FY26).
- **Equity Grant & RSU Tax Withholding Mechanics** (`filing_excerpts.md`, 2026 Form 10-K, Item 8, Consolidated Statements of Shareholders' Equity & Cash Flows, pp. 35–36):
  - **Common stock issued (APIC)**: `$1,423M` (FY24) → `$1,498M` (FY25) → `$1,603M` (FY26).
  - **Share-based compensation credited to APIC**: `$12,034M` (FY24) → `$13,246M` (FY25) → `$14,562M` (FY26). *(Reconciliation note: Equity-statement APIC SBC slightly exceeds Cash-Flow-statement SBC expense of `$11,688M` / `$12,863M` / `$13,789M`; exact difference cause — e.g., capitalized SBC or timing — is `"Not disclosed in filing_excerpts.md"`.)*
  - **Net share settlement tax withholdings (employee RSUs withheld & paid in cash to tax authorities)**:
    - Cash outflow (`Financing: Payments for taxes related to net share settlement of equity awards`): `$5,441M` (FY24) → `$5,960M` (FY25) → **`$6,793M`** (FY26).
    - Equity impact: APIC `$(3,993)M` / Retained Earnings `$(1,612)M` (FY24); APIC `$(4,452)M` / Retained Earnings `$(1,655)M` (FY25); APIC `$(4,918)M` / Retained Earnings `$(2,022)M` (FY26). Note this cash outflow is **in addition to** headline buybacks and functions economically like a mandatory share retirement to cover employees' tax bills on vested RSUs.
- **Buybacks Are Truly Accretive (Not Merely Mopping Up SBC)**:
  - **Buybacks (`PaymentsForRepurchaseOfCommonStock`)**: `$77,550.0M` (FY23) → `$94,949.0M` (FY24) → `$90,711.0M` (FY25) → `$86,390.0M` (FY26). *(Retained earnings line `Common stock repurchased`: `$95,846M` FY24, `$90,052M` FY25, `$86,485M` FY26; minor variance reflects settlement timing / excise tax accruals, exact reconciliation not disclosed in excerpt.)*
  - **Weighted-Average Diluted Shares (`verified_metrics.json`)**: `15,812.55M` (FY23) → `15,408.09M` (FY24) → `15,004.7M` (FY25) → **`14,720.31M`** (FY26, **`-1.9%` YoY**).
  - **Ending Shares Issued & Outstanding** (`filing_excerpts.md`, Balance Sheet p. 34, thousands): `14,773,260` (FY25) → **`14,532,259`** (FY26).
  - **Dilutive Share-Based Awards (Note 3, p. 37, thousands)**: `64,312` (FY24) → `56,197` (FY25) → `58,371` (FY26) — negligible overhang relative to `14,661,935` thousand basic shares.

### 2.3 CapEx / D&A Anomaly (`0.67x`): Maintenance vs. AI/Cloud & Licensed Intangibles Shift
- Per `us-sector-matrix.md` §2, `CapEx / D&A < 1.0x` while growing triggers an under-investment check. In FY2026, Apple's CapEx **fell** from `$12,715.0M` (FY25) to **`$9,041.0M`** while D&A **rose** from `$11,698.0M` to **`$13,423.0M`**, pushing `CapEx / D&A` to **`0.67x`** (vs. `1.09x` FY25, `0.83x` FY24, `0.95x` FY23).
- Cross-referencing `filing_excerpts.md` suggests Apple is **not starving AI/infrastructure** — it is **routing spend outside traditional PP&E CapEx**:
  1. **Expensed R&D AI Infrastructure**: R&D rose **`32%`** YoY (`$34,550.0M` → `$45,765.0M`), explicitly driven by *"higher infrastructure-related costs, including investments in artificial intelligence, and headcount-related expenses"* (Item 7, p. 27).
  2. **Capitalized Intangibles**: `IntangibleAssetsNetExcludingGoodwill` (`raw_edgar.json`) nearly doubled (`$13,301.0M` → `$25,700.0M`); Investing `Other` outflow expanded (`$(1,480)M` → `$(2,389)M`); `Other current and non-current assets` OCF outflow jumped (`$(9,197)M` → `$(21,117)M`).
  3. **Variable Lease Payments (Output-Based)**: Off-balance-sheet variable lease costs jumped from `$13.8B` (FY24) → `$16.1B` (FY25) → **`$17.7B`** (FY26) (Item 8, Lease footnote snippet), likely reflecting dedicated third-party tooling/compute/data-center capacity.
- **Forensic Takeaway**: Because R&D (`$45,765.0M`), variable leases (`$17.7B`), and licensed intangibles absorb AI/infra outlays, `CapEx / D&A = 0.67x` does not automatically imply physical under-investment, **but** Note 6 and supplier-lease terms must be reviewed to confirm cash timing and durability (see RF-1).

---

## 3. Capital Allocation, Moat & Working Capital

### 3.1 Moat, Capital Efficiency & Working Capital Metrics (`FY2023–FY2026`)
Source: `verified_metrics.json`. *(Note: `valuation_and_reverse_dcf` is `null` in `verified_metrics.json`, so WACC and `ROIC − WACC` spread are not yet computed in this forensic module.)*

| Metric | FY2023 | FY2024 | FY2025 | FY2026 | Benchmark / Observation |
| :--- | ---: | ---: | ---: | ---: | :--- |
| Gross Margin (%) | `44.13%` | `46.21%` | `46.91%` | **`48.79%`** | Secular expansion aided by Services & FY26 mix/tariff refunds |
| Operating Margin (%) | `29.82%` | `31.51%` | `31.97%` | **`33.01%`** | Absorbed `+32%` R&D surge via GM expansion + SG&A leverage |
| **Gross Profitability (Novy-Marx, `GP/TA`)** | `47.97%` | `49.5%` | `54.34%` | **`57.74%`** | Exceptional asset productivity (elite quality factor signal) |
| **ROIC (%)** *(uses current-cash IC)* | `78.93%` | `85.07%` | `86.25%` | **`88.41%`** | NOPAT `$131,200.52M` / IC `$148,394.0M`; WACC pending |
| **ROIIC (%)** *(FY26 vs. FY25)* | — | — | — | **`103.89%`** | High incremental return on capital deployed |
| **Goodwill & Intangibles % Assets** | `0.0%`* | `0.0%`* | `3.7%` | **`6.35%`** | Well below `40%` roll-up M&A flag (`us-sector-matrix.md` §1) |
| **DSO (days)** *(trade AR only)* | `28.1` | `31.2` | `34.9` | `33.4` | Excludes `Vendor non-trade receivables` (see RF-3) |
| **DIO (days)** | `10.8` | `12.6` | `9.4` | **`21.6`** | **More than doubled YoY** (see RF-2) |
| **DPO (days)** | `106.7` | `119.7` | `115.4` | **`122.4`** | Supplier-funded float expanded to offset inventory build |
| **Cash Conversion Cycle (days)** | `-67.8` | `-75.9` | `-71.1` | **`-67.4`** | Remains deeply negative, though less negative than FY24–FY25 |

*\*`raw_edgar.json` did not extract `intangible_assets` for FY2023–FY2024 and has no `goodwill` key in any year (`verify_us_financials.py` defaulted missing keys to `0.0`). This reflects XBRL tagging/materiality presentation, not confirmation of literally zero intangibles in FY2023–FY2024. Also note `invested_capital` excludes non-current marketable securities (`$80,213M` in FY26) and finance leases.*

- **Deferred Revenue Check (`us-sector-matrix.md` §1)**:
  - Current Deferred Revenue (`raw_edgar.json`): `$8,061.0M` (FY23) → `$8,249.0M` (FY24) → `$9,055.0M` (FY25) → **`$9,636.0M`** (FY26).
  - Total Deferred Revenue (current + non-current, Note 2, `filing_excerpts.md`, p. 37): **`$14.8B`** (FY26) vs. **`$13.7B`** (FY25), expected realization: `65%` `<1 yr`, `22%` `1–2 yrs`, `11%` `2–3 yrs`, `2%` `>3 yrs`.
  - **Qualitative Signal**: Deferred revenue grew modestly relative to consolidated revenue (`+15.06%`) and Services (`+13%`), consistent with MD&A's attribution of Services growth to *advertising and cloud services* (recognized rapidly/usage-based) rather than bundled multi-year hardware-deferred obligations.
- **Rule of 40 Components (`us-sector-matrix.md` §1)**: Not pre-computed in `verified_metrics.json`; reported separately: `revenue_yoy_pct` = **`15.06%`**, `fcf_ex_sbc_margin_pct` = **`25.53%`**.

### 3.2 Segment, Product & Geographic Revenue / Gross Margin Mix
Source: `filing_excerpts.md`, FY2026 Form 10-K, Item 7 MD&A (pp. 25–27) and Q3 FY2026 Form 10-Q, Item 2 (pp. 14–15). *(Apple reports segment **operating income** in Note 14; Note 14 table is truncated before the segment margin table in `filing_excerpts.md` — segment EBIT margins are `"Not disclosed in filing_excerpts.md"`.)*

**Products & Services Net Sales & Gross Margin (`$M`):**

| Category | FY2024 | FY2025 | FY2025 YoY | FY2026 | FY2026 YoY | Key MD&A Driver (FY26) |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| iPhone | `$201,183` | `$209,586` | `4%` | `$254,098` | **`21%`** | Higher net sales of Pro models |
| Mac | `$29,984` | `$33,708` | `12%` | `$37,929` | `13%` | Higher net sales of laptops |
| iPad | `$26,694` | `$28,023` | `5%` | `$27,929` | `—%` | Relatively flat |
| Wearables, Home & Accessories | `$37,005` | `$35,686` | `(4)%` | `$35,577` | `—%` | Relatively flat |
| **Services** *(1)* | `$96,169` | `$109,158` | `14%` | `$123,301` | `13%` | Advertising & cloud services |
| **Total Net Sales** | **`$391,035`** | **`$416,161`** | **`6%`** | **`$478,834`** | **`15%`** | — |
| Products Gross Margin (`$M` / `%`) | `$109,633` / `37.2%` | `$112,887` / `36.8%` | — | **`$139,659` / `39.3%`** | — | Mix + **tariff refunds**, less memory costs |
| Services Gross Margin (`$M` / `%`) | `$71,050` / `73.9%` | `$82,314` / `75.4%` | — | **`$93,943` / `76.2%`** | — | Higher sales + mix, less higher costs |
| **Total Gross Margin (`$M` / `%`)** | `$180,683` / `46.2%` | `$195,201` / `46.9%` | — | **`$233,602` / `48.8%`** | — | — |

*(1) Services includes amortization of deferred value of services bundled with certain products. Q3 FY2026 10-Q partial check: iPhone 3M `$54,252M` vs `$44,582M` (`22%`), 9M `$196,515M` vs `$160,561M` (`22%`); Mac 3M `$10,352M` vs `$8,046M` (`29%`; remaining categories truncated in excerpt).*

**Geographic Reportable Segments (`$M`):**

| Segment | FY2024 | FY2025 | FY25 YoY | FY2026 | FY26 YoY | Q3 FY26 / 9M FY26 YoY (10-Q) | FX / Mix Note |
| :--- | ---: | ---: | ---: | ---: | ---: | :---: | :--- |
| Americas | `$167,045` | `$178,353` | `7%` | `$198,083` | `11%` | `11%` / `11%` | iPhone, Services, Mac |
| Europe *(incl. India/MEA)* | `$101,328` | `$111,032` | `10%` | `$127,604` | `15%` | `22%` / `16%` | Favorable FX tailwind |
| **Greater China** | `$66,952` | `$64,377` | **`(4)%`** | `$82,378` | **`28%`** | `22%` / `30%` | Favorable RMB; higher iPhone / **lower Services** mix (Note 2) |
| Japan | `$25,052` | `$28,703` | `15%` | `$30,908` | `8%` | `13%` / `10%` | Unfavorable JPY headwind |
| Rest of Asia Pacific | `$30,658` | `$33,696` | `10%` | `$39,861` | `18%` | `16%` / `19%` | iPhone, Services, Mac |
| **Total Net Sales** | **`$391,035`** | **`$416,161`** | **`6%`** | **`$478,834`** | **`15%`** | **`16%` / `16%`** | — |

### 3.3 Capital Deployment Mix (`FY2023–FY2026`, `$M`)
Source: `verified_metrics.json`, `raw_edgar.json`, and `filing_excerpts.md` (p. 36).

| Use of Cash / Investment | FY2023 | FY2024 | FY2025 | FY2026 | % of Revenue (FY26) |
| :--- | ---: | ---: | ---: | ---: | ---: |
| **R&D Expense** *(expensed on I/S)* | `$29,915.0` | `$31,370.0` | `$34,550.0` | **`$45,765.0`** | `9.56%` *(MD&A: `+32%` YoY)* |
| **CapEx** *(PP&E)* | `$10,959.0` | `$9,447.0` | `$12,715.0` | **`$9,041.0`** | — |
| **Share Buybacks** *(cash flow)* | `$77,550.0` | `$94,949.0` | `$90,711.0` | **`$86,390.0`** | — |
| **Dividends Paid** *(cash flow)* | `$15,025.0` | `$15,234.0` | `$15,421.0` | **`$15,721.0`** | `$1.06`/sh declared (`$1.02` FY25, `$0.98` FY24) |
| **RSU Tax Withholdings** *(cash flow)* | Not in excerpt | `$5,441` | `$5,960` | **`$6,793`** | — |
| **Debt Reduction** *(Term repaid / Net CP)* | — | `$9,958` repaid / `+$3,960` CP | `$10,932` repaid / `$2,032` CP *(issued `$4,481`)* | **`$12,396` repaid / `$5,911` CP** *(zero issued)* | Active deleveraging |
| *Memo: True FCF (`FCF − SBC`)* | *`$88,751.0`* | *`$97,119.0`* | *`$85,904.0`* | *`$122,267.0`* | *`25.53%`* |

- **Balance-Sheet Regime Shift**: In FY2024–FY2025, buybacks alone were close to or above `FCF − SBC`, pushing Retained Earnings into accumulated deficit (`$(19,154)M` FY24, `$(14,264)M` FY25). In FY2026, Apple moderated buybacks slightly (`$86,390.0M`) while `True FCF` surged to `$122,267.0M`, simultaneously funding buybacks, dividends, RSU tax withholdings, and `$12,396M` / `$5,911M` debt/CP paydowns — flipping Retained Earnings back to **`+$13,700M`** and lifting Total Equity from `$73,733.0M` to **`$112,093.0M`** (`negative_equity_flag: false` in all years).

---

## 4. Balance Sheet, Debt Wall & Off-Balance-Sheet Risks

### 4.1 Liquidity vs. Total Debt & Lease Position (`FY2025–FY2026`, `$M`)
Source: `verified_metrics.json`, `raw_edgar.json`, and `filing_excerpts.md` (FY2026 10-K, Item 7 p. 27, Item 8 p. 34 & Lease footnote).

| Balance Sheet Item | FY2025 | FY2026 | Source / Forensic Note |
| :--- | ---: | ---: | :--- |
| Cash & cash equivalents | `$35,934.0` | `$36,305.0` | `raw_edgar.json` |
| Short-term marketable securities | `$18,763.0` | `$20,417.0` | `raw_edgar.json` |
| **Total Cash & ST Investments** *(current only)* | **`$54,697.0`** | **`$56,722.0`** | Used by `verified_metrics.json` for `net_debt` |
| **Non-current marketable securities** | `$77,723` | **`$80,213`** | FY2026 10-K BS p. 34 (*excluded* from `net_debt`) |
| **Total Cash, Equivalents & Marketable Securities** | — | **`$136.9B`** | Per MD&A Item 7, p. 27 (current + non-current) |
| Commercial paper (`ST`) | `$7,979` | `$1,997` | FY2026 10-K BS p. 34 |
| Term debt — current | `$12,350` | `$9,906` | FY2026 10-K BS p. 34 |
| Term debt — non-current (`long_term_debt`) | `$78,328.0` | `$68,208.0` | `raw_edgar.json` |
| Operating lease liabilities — current | `$1,579.0` | `$1,554.0` | `raw_edgar.json` / Lease footnote |
| Operating lease liabilities — non-current | `$10,911.0` | `$11,358.0` | `raw_edgar.json` / Lease footnote |
| **Total Debt incl. Operating Leases** | **`$111,147.0`** | **`$93,023.0`** | `verified_metrics.json` |
| *Memo: Finance lease liabilities — current* | *`$538`* | *`$700`* | Lease footnote (*excluded* from `total_debt_incl_lease`; non-current cut off in excerpt) |
| **Net Debt** *(current-cash convention only)* | `$56,450.0` | **`$36,301.0`** | `verified_metrics.json` (**flips to net cash** once `$80,213M` non-current securities are included) |
| **Net Debt / EBITDA** | `0.39x` | **`0.21x`** | De-risked leverage (`EBITDA` `$171,486.0M`) |
| **Current Ratio** | `0.89` | **`1.02`** | `Current Assets` `$173,857.0M` / `Current Liab.` `$169,915.0M` |
| **Interest Coverage (`EBIT / Interest Expense`)** | **`null`** | **`null`** | **FY2023 was `29.06x`** (`$3,933.0M` interest expense); discontinued after FY2023 |

- **Discontinued `InterestExpense` Disclosure**: After FY2023 (`us-gaap:InterestExpense = $3,933.0M`), Apple ceased separate `InterestExpense` XBRL disclosure on the income statement, rolling interest expense and interest income into `Other income/(expense), net` (`$269M` FY24, `$(321)M` FY25, `$1,174M` FY26). Consequently, `interest_coverage_x` is `null` in `verified_metrics.json` for FY2024–FY2026.

### 4.2 Debt Maturity Ladder, Leases & Off-Balance-Sheet Commitments
Source: `filing_excerpts.md`, FY2026 Form 10-K, Item 7 *Liquidity and Capital Resources* (p. 27) and Item 8 Lease footnote.

| Obligation Category | Payable Within 12 Months | Total Remaining Obligation | Notes / Disclosure Gaps |
| :--- | :---: | :---: | :--- |
| **Fixed-Rate Notes (Principal)** | **`$10.0B`** | **`$78.7B`** | Year-by-year Year 2–3+ maturity ladder: *Not disclosed in `filing_excerpts.md`* |
| **Fixed-Rate Notes (Future Interest)** | **`$2.4B`** | **`$34.4B`** | Provides cash-interest run-rate anchor absent Income Statement line |
| **Commercial Paper** | **`$2.0B`** | **`$2.0B`** | Balance sheet carrying value `$1,997M` (down from `$7,979M` FY25) |
| **Fixed Lease Payment Obligations** | **`$2.8B`** | **`$17.8B`** | Corporate, data center, manufacturing & retail space |
| **Variable Lease Costs (Off-Balance-Sheet)** | — *(annual expense)* | `$17.7B` (FY26) | Up from `$16.1B` (FY25) and `$13.8B` (FY24); **not capitalized** in lease liabilities (vs. `$2.1B` fixed operating lease cost in FY26 & FY25, `$2.0B` FY24) |
| **Non-Cash ROU Assets Added** | — | `$2.7B` (FY26) | vs. `$2.8B` (FY25) and `$1.0B` (FY24); total ROU assets `$12,815M` (`$11,636M` op. + `$1,179M` finance) |
| **Manufacturing Purchase Obligations** | *Not disclosed in excerpt* | *Not disclosed in excerpt* | Heading appears at Item 7 p. 27, cut off by 12,000-char excerpt limit |
| **Contingent Liabilities / Legal** | *Not disclosed in excerpt* | *Not disclosed in excerpt* | Note 11 / Item 3 not included in `filing_excerpts.md` |

- **Key Off-Balance-Sheet Takeaway**: Apple's **`$17.7B` annual variable lease cost** (primarily output-based supplier/tooling/data-center payments) dwarfs its `$2.1B` fixed operating lease cost and its `$1,554.0M` current / `$11,358.0M` non-current capitalized operating lease liabilities — representing a substantial economic commitment not reflected in `total_debt_incl_lease`.

### 4.3 Form 4 Insider Trading Activity (Nov–Dec 2026)
Source: `raw_edgar.json` (`meta.recent_form4`). **10 of 10** most recent filings are **Code `S` open-market sales** with **zero Code `P` open-market purchases**. *(Note: `summary` strings in `raw_edgar.json` are truncated at 300 chars; Rule 10b5-1 checkbox/footnotes and truncated `price_per_share` values must be confirmed in full EDGAR XML. Total shares/dollars are not summed manually per Zero Mental Math rule.)*

| Filing Date | Reporting Date | Insider | Position | Code | Shares | Value (`USD`) | Price/Sh (shown) | Accession No. |
| :--- | :--- | :--- | :--- | :---: | ---: | ---: | ---: | :--- |
| `2026-12-17` | `2026-12-15` | Ben Borders | Principal Accounting Officer | `S` | `114` | `$37,236.96` | *(truncated)* | `0001140361-26-048649` |
| `2026-12-17` | `2026-12-15` | Jennifer Newstead | SVP, GC & Gov't Affairs | `S` | `2,398` | `$797,143.16` | *(truncated)* | `0001140361-26-048647` |
| `2026-12-10` | `2026-12-08` | Jennifer Newstead | SVP, GC & Gov't Affairs | `S` | `2,398` | `$840,187.26` | *(truncated)* | `0001140361-26-047716` |
| `2026-12-03` | `2026-12-01` | Jennifer Newstead | SVP, GC & Gov't Affairs | `S` | `2,398` | `$841,530.14` | *(truncated)* | `0001140361-26-046868` |
| `2026-11-30` | `2026-11-25` | **Sabih Khan** | **COO** | `S` | **`55,000`** | **`$19,215,900.0`** | `$349.38` | `0001140361-26-046128` |
| `2026-11-25` | `2026-11-24` | Jennifer Newstead | SVP, GC & Gov't Affairs | `S` | `2,398` | `$833,448.88` | *(truncated)* | `0001140361-26-045775` |
| `2026-11-19` | `2026-11-17` | Jennifer Newstead | SVP, GC & Gov't Affairs | `S` | `2,398` | `$845,942.46` | *(truncated)* | `0001140361-26-044952` |
| `2026-11-18` | `2026-11-16` | **Arthur D Levinson** | **Director** | `S` | **`36,792`** | **`$12,960,349.92`** | `$352.`*(trunc.)* | `0001140361-26-044773` |
| `2026-11-12` | `2026-11-10` | Jennifer Newstead | SVP, GC & Gov't Affairs | `S` | `2,399` | `$842,912.64` | *(truncated)* | `0001140361-26-043484` |
| `2026-11-05` | `2026-11-03` | Jennifer Newstead | SVP, GC & Gov't Affairs | `S` | `2,399` | `$781,474.25` | *(truncated)* | `0001140361-26-042149` |

- **Pattern**: Jennifer Newstead executed 7 consecutive weekly sales (every 7 days) of `2,398–2,399` shares starting on the exact FY2026 10-K filing date (`2026-11-03`) — strongly consistent with a pre-scheduled Rule 10b5-1 program. The two large block sales (COO Sabih Khan and Director Arthur D Levinson) are evaluated under RF-7 below.

---

## 5. Forensic Red Flags & Anomalies (Strict Four-Part Discipline)

*Per Iron Rule #4 (`us-iron-rules.md`), anomalies are never labeled "fraud". Each item strictly follows: **Observed Fact → Accounting/Business Mechanism → Benign vs. Bearish Interpretation → Next-Quarter Verification Metric**.*

### RF-1: Intangible Assets Surge (`$13,301M` → `$25,700M`) Alongside Falling CapEx (`0.67x` D&A) and Rising Variable Leases / R&D
- **Observed Fact**: `raw_edgar.json` (`us-gaap:IntangibleAssetsNetExcludingGoodwill`) jumped from **`$13,301.0M`** (FY25) to **`$25,700.0M`** (FY26), lifting `goodwill_intang_pct_assets` from `3.7%` to **`6.35%`**. On the FY2026 10-K Balance Sheet (p. 34), non-current `Intangible assets, net` rose from **`$11,093M`** (FY25) to **`$20,278M`** (FY26) — implying additional intangible balances sit in current/other asset lines (e.g., `Other current assets`, which rose from `$14,585M` to `$18,881M`). Simultaneously, CapEx fell from `$12,715.0M` (FY25) to **`$9,041.0M`** (FY26) (`CapEx / D&A = 0.67x`), D&A climbed from `$11,698.0M` to `$13,423.0M`, `R&D` surged **`32%`** (`$34,550.0M` → `$45,765.0M`), `Other current and non-current assets` OCF outflow jumped from `$(9,197)M` to **`$(21,117)M`**, `Investing: Other` outflow grew from `$(1,480)M` to `$(2,389)M`, `Other non-current liabilities` expanded from `$41,549M` to **`$54,332M`**, and off-balance-sheet variable lease costs hit **`$17.7B`** (vs. `$16.1B` FY25, `$13.8B` FY24). **Disclosure gap**: Note 6 (*Intangible Assets*) is **not included in `filing_excerpts.md`**, so exact license/acquisition counterparties and amortization schedules are `"Not disclosed in filing_excerpts.md"`.
- **Accounting/Business Mechanism**: Note 1 (p. 37) states intangible assets are recorded at cost. Unlike self-constructed PP&E (captured in CapEx), acquired or licensed intangibles (e.g., AI foundation-model, content, or semiconductor IP licenses) — particularly multi-year contracts settled over time — appear across `Intangible assets, net`, current asset lines, and `Other non-current liabilities` (deferred license payables), bypassing the PP&E CapEx line while lifting D&A (`DEPI = 0.928`). Meanwhile, third-party cloud/AI compute and output-based equipment leases are expensed directly inside R&D or variable lease costs. Notably, Beneish `AQI` (`0.982`) *masks* this non-current intangible surge because `Current Assets` grew sharply at the same time.
- **Benign vs. Bearish Interpretation**:
  - *Benign*: Capital-light AI deployment following Q3 FY26's `Siri AI` launch — Apple avoids hyperscaler-scale GPU depreciation overhang by licensing IP/capacity and paying via R&D/variable leases, preserving `88.41%` ROIC and `$122,267.0M` True FCF.
  - *Bearish*: Heavy external payments disguised outside traditional CapEx — deferred license payables potentially inflating `Other non-current liabilities` (`$54,332M`) and future cash outflows, growing off-balance-sheet fixed-like exposure via `$17.7B` variable leases, future amortization/impairment drag on gross margin/R&D, and a signal that Apple is paying third parties to bridge an internal AI deficit.
- **Next-Quarter Verification Metric**: Pull FY2026 Form 10-K **Note 6 (*Intangible Assets*)** directly from EDGAR to inspect gross additions, license vs. acquisition split, and 5-year amortization table; in **Q1 FY2027 10-Q**, monitor (1) `Intangible assets, net` trajectory, (2) `Other non-current liabilities` cash settlements vs. accruals, (3) `CapEx / D&A` vs. `0.67x`, and (4) `R&D % of revenue` vs. `9.56%`.

### RF-2: Inventory Doubling & `DIO` Spike (`9.4` → `21.6` Days)
- **Observed Fact**: Ending inventories (`raw_edgar.json`, `InventoryNet`) jumped from **`$5,718.0M`** (FY25) to **`$14,541.0M`** (FY26), driving `DIO` from **`9.4` days** to **`21.6` days** — more than double FY25 and the highest reading across FY2023–FY2026 (`10.8` → `12.6` → `9.4` → `21.6` days; `verified_metrics.json`). Cash Flow Statement `Inventories` swung from a `+$1,400M` cash inflow (FY25) to a **`$(8,905)M`** cash outflow (FY26) (`filing_excerpts.md`, p. 35).
- **Accounting/Business Mechanism**: Inventories are valued on a FIFO basis (Note 1, p. 37). Rising inventory consumes operating cash (`$(8,905)M` drag, largely offset in FY26 by `Accounts payable` `+$12,171M` and `Other liabilities` `+$13,703M` inflows) and increases exposure to future write-downs or FIFO margin lag if component prices fall or new SKUs sell slower than planned. Contextually, FY2026 Item 7 MD&A (p. 24) flags intensifying industry-wide supply constraints/rising prices for advanced semiconductors, **DRAM memory, and NAND storage**, alongside an expanded Q4 FY26 product launch slate (`iPhone Duo`, `iPhone 18 Pro Max`, `iPhone 18 Pro`, `Watch Series 12`, `Ultra 4`, `AirPods 5`).
- **Benign vs. Bearish Interpretation**:
  - *Benign*: Strategic buffer pre-buy of constrained DRAM/NAND and launch inventory for new form factors (`iPhone Duo` + `iPhone 18 Pro` family) entering the peak holiday Q1 FY2027 quarter, insulating Apple from spot price spikes and supply shortages.
  - *Bearish*: Demand/sell-through shortfall late in Q4 FY26, over-commitment to new form-factor BOMs, or peak-price FIFO inventory flowing into FY2027 COGS and compressing `39.3%` Products Gross Margin (or triggering lower-of-cost-or-NRV write-downs).
- **Next-Quarter Verification Metric**: Q1 FY2027 10-Q **Inventories balance and DIO** (test whether inventory unwinds sharply post-holiday toward historic `9–13` day norms or remains elevated `> 18` days), alongside **Products Gross Margin** vs. `39.3%` and any obsolescence/write-down disclosures.

### RF-3: Uncaptured `Vendor Non-Trade Receivables` & Negative Working Capital Concentration
- **Observed Fact**: Trade AR (`us-gaap:AccountsReceivableNetCurrent`) grew from `$39,777.0M` (FY25) to `$43,817.0M` (FY26), yielding `DSO = 33.4` days and Beneish `DSRI = 0.957`. However, Apple carries a separate current-asset line for **`Vendor non-trade receivables`** that is **excluded** from `raw_edgar.json`'s `accounts_receivable` tag, `DSO`, and `DSRI`. On the Cash Flow Statement (`filing_excerpts.md`, p. 35), `Vendor non-trade receivables` absorbed **`$(6,716)M`** in FY26 (vs. `$(347)M` FY25 and `$(1,356)M` FY24). *(Disclosure note: the exact FY2026 ending balance of `Vendor non-trade receivables` is not reproduced in the local `filing_excerpts.md` / `raw_edgar.json` files because the Balance Sheet excerpt begins at Inventories; verify the task brief's `$39,896M` figure directly against FY2026 Form 10-K, Item 8, p. 34 prior to external publication.)* Concurrently, `Accounts payable` grew from `$69,860.0M` to **`$82,252.0M`**, pushing `DPO` to **`122.4` days** (from `115.4` days FY25) to sustain a negative CCC of **`-67.4` days**.
- **Accounting/Business Mechanism**: Apple procures components directly and resells them to contract manufacturers (EMS partners), creating matched vendor non-trade receivables and trade payables (supplier-funded negative working capital). Standard quantitative screens (`DSRI`, `DSO`) omit these non-trade receivables, understating total counterparty concentration and gross working-capital exposure.
- **Benign vs. Bearish Interpretation**:
  - *Benign*: Normal scale-up matching record Q4 hardware demand (`iPhone` `+21%` YoY) and elevated component pre-purchases, funded costlessly via `122.4`-day `DPO` (`+$12,171M` AP inflow); Apple's `current_ratio` also improved to `1.02` (`0.89` FY25).
  - *Bearish*: Heavy counterparty concentration inside a small set of Asia-based EMS partners (Item 1A p. 5 flags supplier/channel credit and insolvency risk); any geopolitical, tariff, or supply-chain disruption could create timing mismatches between Apple's component payables and EMS receivable collections.
- **Next-Quarter Verification Metric**: Pull exact **FY2026 10-K p. 34 & Note 5** `Vendor non-trade receivables` ending balance and vendor concentration %; in Q1 FY2027 10-Q, track quarterly changes in `Vendor non-trade receivables`, `AP` / `DPO` (vs. `122.4` days), and `CCC` (vs. `-67.4` days).

### RF-4: Undisclosed IEEPA Tariff Refunds Embedded in FY2026 Products Gross Margin (`39.3%`)
- **Observed Fact**: FY2026 Products Gross Margin climbed from `36.8%` (FY25) to **`39.3%`** (`$112,887M` → `$139,659M`), propelling total Gross Margin from `46.91%` to **`48.79%`** (`verified_metrics.json`; `filing_excerpts.md`, Item 7, p. 26–27). MD&A (pp. 24, 26) explicitly states that following the Feb 20, 2026 U.S. Supreme Court ruling striking down certain IEEPA tariffs, Apple ***"recognized any refunds received as a reduction of products cost of sales"*** and names **"tariff refunds"** as a primary driver of FY26 Products Gross Margin expansion. The exact dollar amount is `"Not disclosed in filing_excerpts.md"`.
- **Accounting/Business Mechanism**: Booking refunds of prior tariffs against current-period Products COGS directly inflates GAAP Gross Profit, Operating Income, Piotroski `F8`, and Beneish `GMI` (`0.961`) — with no Non-GAAP break-out. Meanwhile, MD&A (p. 24) warns of **new Section 301 tariffs**, ongoing **Section 232 semiconductor investigation** risk, and **intensifying memory/storage cost inflation**.
- **Benign vs. Bearish Interpretation**:
  - *Benign*: Refunds simply reimburse an abnormal prior tariff drag; structural gross margin power remains intact on `iPhone Pro` mix and `76.2%` Services GM.
  - *Bearish*: Peak-margin illusion — FY2027 faces a double headwind as non-recurring IEEPA refunds fade while Section 301 tariffs and surging DRAM/NAND costs hit Products COGS simultaneously (MD&A p. 26 cautions *"gross margins will be subject to volatility and downward pressure"*).
- **Next-Quarter Verification Metric**: Q1 FY2027 10-Q **Products Gross Margin** vs. `39.3%`, any MD&A quantification of residual tariff refunds vs. Section 301/memory-cost headwinds, and `Other current assets` (`$18,881M` FY26 baseline) for any uncollected tariff refund receivables.

### RF-5: Revenue Concentration (`iPhone`, `Greater China`) & Services Regulatory / Advertising Exposure
- **Observed Fact**: FY2026 `+15.06%` revenue growth leaned heavily on **`iPhone` (`+21%`, `$254,098M`)**, **`Services` (`+13%`, `$123,301M`)**, and **`Mac` (`+13%`, `$37,929M`)**, while **`iPad` (`$27,929M`, `—%`)** and **`Wearables` (`$35,577M`, `—%`)** stalled. **Greater China** swung from `(4)%` (FY25) to **`+28%`** (FY26, `$82,378M`), aided by RMB strength — though Q3 FY26 10-Q shows deceleration from `9M FY26` (`+30%`) to `Q3 FY26` (`+22%`), and Note 2 notes **lower Services mix in Greater China**. Services GM hit **`76.2%`** (vs. `75.4%` FY25, `73.9%` FY24), led by **"advertising and cloud services"** (MD&A p. 26); total deferred revenue (`$14.8B` vs. `$13.7B`) grew slower than Services/total revenue. *(Exact Google TAC / DOJ antitrust / EU DMA risk paragraphs lie outside the 8,000-char Item 1A excerpt: `"Not disclosed in filing_excerpts.md"`.)*
- **Accounting/Business Mechanism**: High-margin advertising/licensing payments (such as search-default traffic acquisition payments) carry exceptionally high incremental gross margin, giving Services outsized leverage to consolidated operating profit; flat multi-year `iPad`/`Wearables` increase earnings cyclicality around `iPhone` upgrade cycles and China FX/macro.
- **Benign vs. Bearish Interpretation**:
  - *Benign*: Super-cycle `iPhone Pro` / `iPhone Duo` + `Siri AI` adoption re-accelerates China hardware penetration and seeds long-tail Services monetization across a larger installed base.
  - *Bearish*: FX-assisted replacement peak in Greater China masks local competition and weaker Services attach; regulatory/antitrust rulings curbing high-margin advertising/TAC or App Store economics would compress Services GM (`76.2%`) disproportionately.
- **Next-Quarter Verification Metric**: Q1 FY2027 **Greater China YoY growth & FX commentary** (vs. FY26 `+28%` / Q3 `+22%`), **Services YoY growth & GM %** (vs. `+13%` / `76.2%`), `iPad`/`Wearables` inflection, and full **Item 1A / Item 3 / Note 11** review for Google TAC, DOJ, and EU DMA contingencies.

### RF-6: Effective Tax Rate Volatility & Discontinued `InterestExpense` Disclosure
- **Observed Fact**: `effective_tax_rate_pct` moved from `14.72%` (FY23) → **`24.09%`** (FY24, `$29,749.0M` tax expense; State Aid year) → `15.61%` (FY25, `$20,719.0M`) → **`16.99%`** (FY26, `$27,062.0M`) (`verified_metrics.json`). MD&A (p. 27) cites a *"higher effective tax rate on foreign earnings,"* U.S. Treasury Dec 2024 FX loss regulations, and Q1 FY25 State Aid FX revaluations. Separately, Apple stopped separately disclosing `us-gaap:InterestExpense` after FY2023 (`$3,933.0M`, `29.06x` coverage), leaving FY24–FY26 `interest_coverage_x` as `null` inside `verified_metrics.json`.
- **Accounting/Business Mechanism**: Tax regime changes distort YoY Net Income growth relative to EBIT growth and directly alter `verified_metrics.json`'s `NOPAT` / `ROIC` (`88.41%`) / `ROIIC` (`103.89%`), which use actual effective tax rates rather than a static 21% statutory rate. Netting interest expense into `Other income/(expense), net` (`$1,174M` FY26) reduces standalone debt-service visibility (though Item 7 p. 27 discloses `$2.4B` Notes interest due within 12 months and `$34.4B` total future interest).
- **Benign vs. Bearish Interpretation**:
  - *Benign*: Active deleveraging + yields on `$136.9B` cash & marketable securities turned `Other income/(expense), net` positive (`$1,174M`), making default/coverage risk negligible; `16.99%` ETR remains below the 21% U.S. statutory rate.
  - *Bearish*: Structural upward normalization of Apple's ETR toward global minimum / foreign tax floors and the 21% U.S. statutory rate creates an ongoing earnings and FCF headwind versus FY23 (`14.72%`) and FY25 (`15.61%`).
- **Next-Quarter Verification Metric**: Pull **FY2026 10-K Note 8 (*Income Taxes*)** (rate reconciliation & Pillar Two impact) and debt/investment-income footnote; monitor Q1 FY2027 ETR vs. `16.99%`.

### RF-7: One-Sided Form 4 Insider Selling Cluster (Nov–Dec 2026)
- **Observed Fact**: All 10 of 10 recent Form 4 filings (`2026-11-05` to `2026-12-17`, `raw_edgar.json`) are Code `S` sales (zero Code `P` purchases), including COO **Sabih Khan** (`55,000` shares, `$19,215,900.0`, `$349.38`/sh), Director **Arthur D Levinson** (`36,792` shares, `$12,960,349.92`), Principal Accounting Officer **Ben Borders** (`114` shares, `$37,236.96`), and SVP/GC **Jennifer Newstead** (7 weekly sales of `2,398–2,399` shares each).
- **Accounting/Business Mechanism**: RSU-heavy executive compensation drives recurring vesting liquidity; Jennifer Newstead's identical weekly cadence fits a pre-scheduled Rule 10b5-1 trading plan (though truncated `summary` fields do not confirm the 10b5-1 checkbox).
- **Benign vs. Bearish Interpretation**:
  - *Benign*: Routine post-10-K diversification and automated 10b5-1 selling into strength following a strong fiscal year (`+15.06%` revenue, `+18.0%` net income).
  - *Bearish*: Elevated discretionary-looking block sales by the COO and a long-tenured Director near `$349–$352`/sh — with zero insider buying — warrant caution if management sees near-term peak margins entering FY2027 tariff/memory headwinds.
- **Next-Quarter Verification Metric**: Check full **Form 4 XML footnotes** (via accession numbers in Section 4.3) to distinguish 10b5-1 vs. discretionary sales, and monitor post-Q1 FY2027 earnings Form 4 filings for selling acceleration or any Code `P` purchases.

---

## 6. Pending Full-10-K Verification Checklist (Disclosure Gaps in Excerpts)
Before final external publication, the lead analyst / Phase 5 audit should confirm these items directly from the complete FY2026 Form 10-K (`0000320193-26-000026`):
1. **Note 6 (*Intangible Assets*)**: Counterparty/type breakdown, additions, and amortization schedule explaining the jump from `$11,093M` to `$20,278M` (non-current) / `$13,301M` to `$25,700M` (XBRL).
2. **Item 8, p. 34 & Note 5 (*Vendor non-trade receivables*)**: Exact FY2026 ending balance (confirm task brief's `$39,896M` figure) and vendor concentration %.
3. **Item 7, p. 27 (*Manufacturing Purchase Obligations*)**: Truncated section heading; pull exact contractual commitment table.
4. **Note 8 (*Income Taxes*)**: Exact FY2024 EU State Aid charge dollar amount and FY2026 Pillar Two / foreign tax rate reconciliation.
5. **Debt & Lease Footnotes**: Year-by-year debt maturity ladder (Years 2–3+) and non-current **finance lease liability** balance (excluded from `verified_metrics.json`'s `total_debt_incl_lease`).
6. **Item 1A (Full) / Item 3 / Note 11**: Google TAC / DOJ antitrust / EU DMA regulatory exposure and litigation contingencies.
7. **Equity Statement vs. Cash Flow Statement Reconciliations**: Confirm difference drivers between APIC `SBC` (`$14,562M`) vs. CFS `SBC` (`$13,789M`), and Retained Earnings `Common stock repurchased` (`$86,485M`) vs. CFS buybacks (`$86,390M`).
8. **Valuation / WACC Pairing**: Once `market_context.json` populates `verified_metrics.json["valuation_and_reverse_dcf"]`, pair `ROIC` (`88.41%`) against WACC and compare `FCF_ex_SBC` (`$122,267.0M`) against Reverse DCF implied growth.
