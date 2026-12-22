# US Equity Sector Calibration Matrix

Before running forensic interpretation or valuation, route the ticker to its sector module. Never apply industrial ratios blindly to financial institutions or REITs.

## 1. Tech, Software / SaaS & Asset-Light Compounders (`non_financial`)
- **Primary Metrics**:
  - **True FCF**: `FCF − SBC` and `FCF_ex_SBC Margin` (mandatory; SBC is a real economic dilution cost).
  - **SBC Burden**: `SBC / Revenue` and `SBC / OCF` (flag if `SBC / OCF > 15%`).
  - **Net Dilution**: YoY change in diluted share count (check if buybacks merely offset SBC grants).
  - **Capital Efficiency**: ROIC vs. WACC, ROIIC, Gross Profitability (`Gross Profit / Total Assets`, Novy-Marx), Rule of 40 (`Revenue Growth % + FCF_ex_SBC Margin %`).
  - **Deferred Revenue / RPO**: Track Remaining Performance Obligations (RPO) and current deferred revenue growth vs. reported revenue growth.
- **Red Flags**:
  - Widening GAAP vs. Non-GAAP operating margin gap (> 500 bps excluding one-time M&A).
  - Capitalized software development costs rising faster than R&D expense.
  - Serial roll-up M&A with `Goodwill + Intangibles > 40% of Total Assets`.

## 2. Consumer, Industrials, Hardware & Healthcare/Pharma (`non_financial`)
- **Primary Metrics**:
  - **Working Capital & Cash Conversion Cycle**: DSO + DIO − DPO; check if receivables or inventory grow faster than revenue.
  - **Quality & Forensic Scores**: Piotroski F-Score (0–9), Beneish M-Score (threshold `−1.78`), Sloan Accruals Ratio (`(Net Income − OCF) / Avg Total Assets`, flag if `> +5%`).
  - **Reinvestment & Maintenance**: `CapEx / D&A` (if `< 1.0x` while claiming growth, check for under-investment).
  - **Negative Book Equity (Buyback Machines)**: For mature US buyback compounders (e.g., MCD, SBUX, HD, LOW), negative book equity makes Debt/Equity meaningless — use `Net Debt / EBITDA`, `Interest Coverage (EBIT / Interest Expense)`, and `EV / FCF` instead.
  - **Pharma Specific**: Patent cliff timeline (loss of exclusivity on top 3 drugs), R&D % of revenue, acquired IPR&D charges.

## 3. US Banks & Diversified Financials (`bank_financial`)
- **Disabled Metrics**: EV/EBITDA, Inventory Days, Standard ROIC, Traditional OCF/FCF, Beneish M-Score, Piotroski Asset Turnover.
- **Mandatory Replacements**:
  - **Capital Adequacy**: CET1 Ratio, Tier 1 Leverage Ratio, Tangible Common Equity / Tangible Assets (TCE/TA), AOCI unrealized securities losses (HTM vs. AFS bond book).
  - **Profitability**: Net Interest Margin (NIM), Return on Average Assets (ROAA), Return on Tangible Common Equity (ROTCE), Efficiency Ratio (`Non-Interest Expense / Revenue`).
  - **Credit Quality**: Non-Performing Loans (NPL / Total Loans), Net Charge-Offs (NCO), Allowance for Credit Losses (ACL / Total Loans), Commercial Real Estate (CRE) & office loan exposure.
  - **Valuation**: `P / TBV` (Price to Tangible Book Value) vs. ROTCE.

## 4. US Equity REITs (`reit`)
- **Disabled Metrics**: GAAP P/E (distorted by real estate depreciation), Standard FCF, Beneish M-Score.
- **Mandatory Replacements**:
  - **Cash Earnings**: FFO (Funds From Operations) and AFFO (Adjusted FFO, net of recurring maintenance CapEx & straight-line rent adjustments).
  - **Portfolio Health**: Same-Store NOI growth, occupancy rate, weighted average lease term (WALT), leasing spreads.
  - **Leverage**: `Net Debt / Adjusted EBITDAre`, Fixed Charge Coverage Ratio, % Fixed-Rate vs. Floating-Rate debt, debt maturity ladder (next 3 years).
  - **Valuation**: `P / AFFO`, Implied Cap Rate vs. Private Market Cap Rate, Dividend Payout Ratio (`Dividends / AFFO`, healthy `< 85%`).
