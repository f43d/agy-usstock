# US GAAP Forensic Findings: Oracle Corporation (ORCL)

- **Primary Baseline**: FY2026 Form 10-K (ended `2026-05-31`, filed `2026-06-22`, Accession `0001193125-26-277521`), supplemented by Q2 FY2027 Form 10-Q (ended `2026-11-30`, filed `2026-12-15`, Accession `0001193125-26-497485`).
- **Sector Classification**: `non_financial` (Enterprise Software / Database + Hyperscale Cloud Infrastructure).
- **Accounting Identity Gate**: `PASS` across all 4 annual periods (`FY2023–FY2026`, `diff_usd = $0.0`).

## 1. Earnings & Accounting Quality
- **Piotroski F-Score (`5/9`, Neutral)**: Passes profitability (`F1`, `F2`, `F4`), leverage-to-assets ratio (`F5`), and current ratio (`F6`, improved to `1.12x` via cash raise), but fails `F3` (ROA fell as total assets jumped from `$168.36B` to `$261.76B`), `F7` (diluted shares expanded `+1.67%` YoY to `2,914M`), `F8` (gross margin not reported as a single XBRL subtotal), and `F9` (asset turnover compressed sharply).
- **Beneish M-Score (`-2.609`, NORMAL)** & **Sloan Accruals (`-6.92%`, NORMAL)**: Strong OCF (`$31.977B`, `+53.58%` YoY) versus GAAP net income (`$17.087B`) yields negative accruals (`TATA = -0.0569`), ruling out aggressive accrual stuffing. `DSO` edged up mildly from `54.4` to `56.3` days (`DSRI = 1.034`).
- **GAAP vs. Non-GAAP Bridge**: Q2 FY2027 shows a wide **863 bps** gap between GAAP operating margin (`33.64%`, `$7.430B`) and Non-GAAP operating margin (`42.27%`, `$9.337B`), driven by quarterly SBC (`$1.140B`) and recurring restructuring/other (`$0.588B`), exceeding our 500 bps SaaS/software red-flag threshold.

## 2. True Cash Generation & SBC Dilution
- **FCF Collapse**: FY2026 OCF jumped `+53.58%` to `$31.977B`, yet CapEx exploded to **`$55.663B`** (`CapEx / D&A = 7.30x`), driving Reported FCF to **`-$23.686B`** and True FCF (`FCF − SBC`) to **`-$28.497B`** (`-42.31%` margin). In H1 FY2027, cash burn accelerated further (`CapEx $59.324B`, Reported FCF `-$29.814B`).
- **SBC & Equity Dilution**: FY2026 SBC of `$4.811B` (`7.14%` of revenue, `15.05%` of OCF — triggering the `>15%` red flag) coincided with buybacks collapsing to `$95M`, lifting diluted shares `+1.67%` YoY to `2,914M` — before Q2 FY2027's additional `86.2M`-share equity raise (`$9.9B` net proceeds), ATM program, and `6.50% Series D Mandatory Convertible Preferred Stock` overhang disclosed in 10-K Item 1A.

## 3. Capital Allocation & Economic Moat
- **ROIC vs. WACC Flip**: FY2026 `ROIC` compressed to **`9.56%`** (down from `13.12%` in FY2024 and `12.12%` in FY2025), falling **`-1.47pp` below WACC (`11.03%`, based on live `5.01%` 10Y Treasury and `1.81` Beta)**. `ROIIC` fell to **`4.20%`**, proving that massive AI data-center capital deployed into `Invested Capital` (`$170.345B`) is currently dilutive to economic returns until GPU clusters reach steady-state utilization.
- **Goodwill & Intangibles**: Decreased from `46.33%` of total assets (`FY2023`) to `23.79%` (`FY2026`) solely because PP&E and cash expanded the denominator (`Total Assets = $261.759B`), not because legacy Cerner goodwill shrank.

## 4. Balance Sheet, Debt Maturity Wall & Off-Balance-Sheet Leases (SEC XBRL Verified)
- **Debt Stack**: FY2026 total debt incl. operating leases reached **`$159.731B`** (`DebtCurrent $7.199B` + `LongTermNotesPayable $122.342B` + `OperatingLeaseLiability $30.190B`), plus **`$7.701B`** in Finance Lease Liabilities (`$11.460B` undiscounted) and `$41.867B` in total undiscounted operating lease payments. `Net Debt` stood at **`$127.837B`** (`Net Debt / EBITDA = 4.53x`, `Interest Coverage = 4.48x`).
- **Debt Maturity Wall (`LongTermDebtMaturitiesRepaymentsOfPrincipal`, face value `$130.105B`)**: Year 1 `$7.210B`, Year 2 `$10.145B`, Year 3 `$5.500B`, Year 4 `$7.250B`, Year 5 `$9.750B`, Thereafter `$90.250B`. FY2026 saw `$46.093B` of new senior long-term debt issued vs. `$6.942B` repaid.
- **Tax Contingencies**: `UnrecognizedTaxBenefits` totaled `$10.126B` (`$4.900B` would impact effective tax rate if recognized).

## 5. Four-Part Forensic Red Flags
1. **CapEx-to-D&A Surge (`7.30x`) & Negative `FCF − SBC` (`-$28.497B`)**:
   - *Observed Fact*: CapEx rose 8.1x in two years (`$6.866B` → `$55.663B`), pushing FY2026 `FCF − SBC` to `-$28.497B` and H1 FY2027 FCF to `-$29.814B`.
   - *Mechanism*: Front-loaded GPU/data-center buildout for `$638B` RPO ahead of ratable cloud revenue recognition, with 6-year server depreciation lives.
   - *Benign vs. Bearish*: Benign = contracted multi-year AI backlog converts into `$30B+` FCF by FY2029; Bearish = 6-year server lives outlast 3–4 year AI GPU economic obsolescence, leaving stranded assets and compressed returns.
   - *Next-Quarter Verification*: Q3 FY2027 CapEx run-rate vs. `$90B–$95B` FY2027 guide, quarterly depreciation step-up (vs. `$4.2B` in Q2), and H2 FY2027 FCF trajectory toward `-$5B`.
2. **ROIC (`9.56%`) Below WACC (`11.03%`) & Elevated Leverage (`4.53x` Net Debt/EBITDA)**:
   - *Observed Fact*: ROIC dropped below WACC (`-1.47pp`) while debt + operating leases hit `$159.731B` (`Interest Coverage 4.48x`, S&P `BBB-`).
   - *Mechanism*: Debt-funded infrastructure expansion raises interest burden (`FY2027` guided `$6.9B–$7.1B`) and capital base faster than immediate NOPAT.
   - *Benign vs. Bearish*: Benign = rapid OCI ramp (`+146%` YoY) lifts EBITDA and restores `ROIC > WACC` by FY2028; Bearish = credit-rating downgrade to junk (`BB+`) raises refinancing spreads across `$39.86B` of 5-year maturities.
   - *Next-Quarter Verification*: Interest coverage (`>= 4.5x`), S&P/Fitch rating outlook, and zero incremental debt beyond the `$20B` FY2030 cap.
3. **Counterparty Concentration & Sequential RPO Pullback (`$664B` → `$638B`)**:
   - *Observed Fact*: Q2 FY2027 RPO declined `-$26B` QoQ after export-control contract removals, while single-customer AI exposure (reportedly `~$300B` OpenAI) and Project Jupiter power delays emerged.
   - *Mechanism*: Multi-year RPO includes cancellable/regulatory-exposed contracts and depends on customer solvency and grid/power delivery.
   - *Benign vs. Bearish*: Benign = acute GPU shortage allows rapid re-leasing at a premium (e.g., Microsoft cluster re-leased in 6.5 hours at `+12%`); Bearish = AI funding winter triggers counterparty renegotiation.
   - *Next-Quarter Verification*: Q3 FY2027 RPO net additions, 12-month RPO conversion (`~$95.7B` baseline), and OCI YoY growth vs. `+75%–81%` cloud guide.
4. **Equity Dilution (`+1.67%` FY2026 + `86.2M` Q2 Shares + Series D Mandatory Convertible Preferred) & 863 bps Non-GAAP Gap**:
   - *Observed Fact*: Diluted shares rose for 4 straight years (`2,766M` → `2,914M`), Q2 issued `86.2M` shares at `$116`, and `$5.787B` FY2026 dividends were funded externally.
   - *Mechanism*: Negative FCF forces Oracle to fund dividends and CapEx via equity/convertible issuance rather than buybacks.
   - *Benign vs. Bearish*: Benign = temporary bridge financing preserves investment-grade rating; Bearish = permanent per-share value dilution at depressed stock prices (`-52%` off 52-week high).
   - *Next-Quarter Verification*: Diluted share count trajectory above `3,000M` and GAAP vs. Non-GAAP operating margin convergence.
