# US GAAP Forensic Deep-Dive: Backblaze, Inc. (NASDAQ: BLZE)

- **Sector Module**: `non_financial` (Tech / Cloud Storage IaaS + SaaS)
- **Primary Filings**: FY2025 Form 10-K (`2026-03-10`, Accession `0001628280-26-016395`), Q3 2026 Form 10-Q (`2026-11-02`, Accession `0001628280-26-068869`), Form 8-K (`2026-08-24`, `2026-11-02`)
- **Accounting Identity Gate**: `PASS` across all 4 annual periods (`FY2022–FY2025`, `diff_usd = 0.0`)

## 1. Reconciliation with Phase 2A Blinded Questions
1. **Blinded Q1 — Why was FY2025 `CapEx / D&A` only `0.18x` (`$4.69M` vs. `$25.59M` D&A)?**
   - **Resolved**: Backblaze acquires the bulk of its data center hard drives and servers via **finance leases** rather than upfront cash purchases (`FY2025 10-K, Note 6`). In FY2025, cash CapEx was `$4.69M`, **capitalized internal-use software** was `$7.56M` (investing cash flow), and **principal payments on finance leases** were `$18.16M` (financing cash flow)—totaling **`$30.42M`** in true infrastructure/software cash outflows vs. `$23.54M` OCF! That is why management's own "Adjusted Free Cash Flow" was **`-$5.4M`** in FY2025 (and only `+$1.9M` in 9M 2026), whereas naive `OCF - CapEx` (`+$18.85M`) overstates cash generation by `+$24.25M`.
2. **Blinded Q2 — What caused `+29.09%` YoY diluted share expansion (`43.54M` → `56.21M`) and post-FY2025 capital changes?**
   - **Resolved**: A Nov 2024 follow-on public equity offering (`7.19M` shares raising `$37.4M` net) annualized into FY2025's weighted-average share count, compounded by continuous RSU vesting (`3.39M` shares), option exercises (`1.58M`), ESPP (`0.62M`), and RSU-settled bonuses (`0.30M`), lifting period-end shares to `58.71M` (YE 2025) and `63.13M` (Sep 30, 2026; Q4 2026 guidance `63.6M–63.8M`). In Aug 2026, Backblaze issued `$201.25M` of 0% Convertible Senior Notes due 2031 (conversion price `$21.94`, capped call to `$33.76`), transforming the balance sheet into `$230.2M` cash vs. `$194.5M` net convertible debt plus `$67.6M+` non-current leases.
3. **Blinded Q3 — What drove the `DSRI = 1.664` (`DSO` `5.2` → `8.7` days) and the `39.35%` Reverse DCF expectation?**
   - **Resolved**: Benign structural shift upmarket—direct sales to enterprise/neocloud customers (`$50K+` ARR cohort up `+109%` YoY to `$50M`, plus the `$335.1M` CoreWeave contract) are invoice-billed rather than credit-card prepay like consumer Computer Backup. The market's high implied FCF growth reflects Q3 2026's breakout (`B2 +47%` YoY, `ARR +53%` YoY, FY2026 revenue raised to `$178M` and Adj. EBITDA margin to `30%–31%`).

## 2. Empirical Earnings & Accounting Quality
- **Piotroski F-Score**: `6 / 9` (`Neutral (4-6)`). Passes: positive OCF (`F2`), improving ROA (`F3`), OCF > NI (`F4`), lower long-term leverage in FY25 (`F5`), higher gross margin (`F8`), higher asset turnover (`F9`). Fails: negative ROA (`F1`), lower current ratio (`F6`: `1.10x` → `1.07x`), and heavy share dilution (`F7`: `+29.09%` YoY).
- **Beneish M-Score**: `-2.96` (`NORMAL`, well below `-1.78`). Elevated `DSRI` (`1.664`) is more than offset by deeply negative `TATA` (`-0.2563`) and favorable `GMI` (`0.892`) and `SGAI` (`0.870`).
- **Sloan Accruals Ratio**: `-27.28%` (`NORMAL`), reflecting `$52.03M` in combined FY2025 non-cash D&A (`$25.59M`) and SBC (`$26.44M`) relative to `-$25.61M` GAAP net loss.
- **GAAP vs. Non-GAAP Bridge (Q3 2026)**: Q3 2026 GAAP net loss was `-$2.36M` (`-5.1%` margin) vs. Non-GAAP net income of `+$6.7M` (`+14.4%` margin) and Adjusted EBITDA of `+$15.2M` (`32.6%` margin)—a **`~1,950 bps` net-margin gap** driven primarily by SBC (`$23.72M` in 9M 2026, `18.5%` of revenue), restructuring (`$5.2M` in 9M 2026), and D&A (`$21.43M` in 9M 2026).

## 3. True Cash Generation, SBC & Dilution Audit
- **FY2025 Cash Waterfall**:
  - OCF: **`$23.54M`** (`+88.28%` YoY)
  - Less Cash CapEx (PP&E): `-$4.69M` → Reported FCF (`verified_metrics.json`): **`$18.85M`** (`12.93%` margin)
  - Less SBC (`$26.44M`, `18.13%` of revenue, **`112.28%` of OCF** — `sbc_ocf_red_flag: true`): **True FCF (`FCF − SBC`) = `-$7.59M`** (`-5.20%` margin)
  - **Economic Infrastructure Reality Check**: Further deducting capitalized internal-use software (`-$7.56M`) and finance lease principal repayments (`-$18.16M`) puts *cash-only* FCF before SBC at `-$6.87M` (management's Adjusted FCF was `-$5.4M`), and *after SBC* at **`-$33.31M`**.
- **9M 2026 Cash Trajectory**: OCF rose to `$22.79M` (vs. `$14.23M` in 9M 2025), PP&E CapEx `$4.36M`, capitalized software `$7.91M`, finance lease principal `$13.03M`, SBC **`$23.72M`** (`104.1%` of OCF). Management's Adjusted FCF turned slightly positive (`+$1.9M`), but `Adjusted FCF − SBC` remains deeply negative (`-$21.8M`), and management guides FY2026 gross PP&E additions (largely lease/convert-funded for CoreWeave/AI buildout) to **55%–65% of revenue** (~`$98M–$116M`)!
- **Dilution**: Weighted-average diluted shares grew `31.66M` (FY22) → `36.01M` (FY23) → `43.54M` (FY24) → `56.21M` (FY25, `+29.09%` YoY) → `62.54M` (Q3 2026; Q4 2026 guidance `63.6M–63.8M`). Buybacks were only `$1.98M` in FY2025 (`$1.38M` in 9M 2026), funded via option/ESPP proceeds—far short of offsetting SBC (`$26.44M` in FY25; `$23.72M` in 9M 2026) and `4.61M` unvested RSUs + `4.50M` vested options (`$8.42` avg strike) + CoreWeave customer warrants (`$21.7M` fair value).

## 4. Forensic Red Flags (Strict 4-Part Discipline)

### Red Flag 1: Data Center Useful Life Extension (Q2 2025) Inflating Gross Margin
- **Observed Fact**: Effective April 1, 2025, Backblaze extended the estimated useful life of data center equipment (hard drives, servers, infrastructure) from `3–5 years` to a uniform **`6 years`** (`FY2025 10-K, Note 6`). Simultaneously, GAAP Gross Margin jumped `+6.56 pp` YoY from `54.33%` (FY24) to `60.89%` (FY25), and D&A fell from `$28.33M` to `$25.59M` despite `$57.31M` net PP&E (`+33.4%` YoY).
- **Mechanism**: Extending depreciable lives spreads historical and leased hardware costs over more quarters, mechanically lowering Cost of Revenue depreciation and boosting GAAP Gross Profit and Operating Income without changing actual cash outflows.
- **Benign vs. Bearish**: *Benign* — Backblaze's own Drive Stats show modern 20TB+ enterprise drives last 5–7 years reliably, aligning accounting with hyperscalers (AWS/MSFT/GOOG also moved to 5–6 years). *Bearish* — Part of the celebrated margin inflection is an accounting tailwind, and AI high-throughput workloads (`B2 Overdrive`) may accelerate drive/server obsolescence before year 6.
- **Next-Quarter Metric**: Track Q4 2026 / FY2026 10-K disclosure of exact D&A savings from the useful-life change and monitor GAAP Gross Margin vs. Adjusted Gross Margin once FY2026's heavy `55%–65%` PP&E additions begin depreciating in 2027.

### Red Flag 2: Finance Leases & Capitalized Software Masking True CapEx Intensity
- **Observed Fact**: FY2025 cash PP&E CapEx was just `$4.69M` (`CapEx / D&A = 0.18x`), while finance lease principal payments were `$18.16M` (`$13.03M` in 9M 2026) and capitalized internal-use software was `$7.56M` (`$7.91M` in 9M 2026; net balance `$40.83M` = `21.3%` of YE 2025 total assets, including `$2.6M` of capitalized SBC).
- **Mechanism**: Under US GAAP, finance-leased hard drives bypass Investing CapEx at inception and appear as Financing cash outflows when repaid; capitalized internal-use software shifts R&D payroll/SBC from Operating Expense to Investing CapEx, inflating both OCF and Adjusted EBITDA.
- **Benign vs. Bearish**: *Benign* — Leasing matches drive payments to recurring storage revenue and preserves upfront liquidity; software capitalization is standard for IaaS platforms. *Bearish* — Investors valuing BLZE on standard `OCF − CapEx` (`$18.85M`) or `Adjusted EBITDA` (`33%`) dramatically understate ongoing hardware/software reinvestment needs, especially with FY2026 PP&E additions guided to `55%–65%` of revenue.
- **Next-Quarter Metric**: Monitor `Adjusted FCF` (net of finance lease principal + capitalized software) and total PP&E additions as % of revenue in Q4 2026 and FY2027 guidance.

### Red Flag 3: Chronic SBC Burden (`112.28%` of OCF) + Customer Warrants + Convertible Overhang
- **Observed Fact**: FY2025 SBC was `$26.44M` (`18.13%` of revenue, `112.28%` of OCF); 9M 2026 SBC rose to `$23.72M` (`18.5%` of revenue, `104.1%` of OCF). Even annual employee bonuses were switched to 100% RSU settlement in 2025 (`FY2025 10-K, Note 14`), ESPP reset provisions triggered extra modification charges (`$1.8M` in 2025), CoreWeave received `$21.7M` in customer warrants, and `$201.25M` of 0% converts add potential dilution above `$21.94` (capped to `$33.76`).
- **Mechanism**: Paying compensation and customer incentives in equity preserves cash and inflates OCF/Adjusted EBITDA while transferring economic value away from common shareholders (`+29.09%` FY25 diluted share growth).
- **Benign vs. Bearish**: *Benign* — As revenue scales toward `$250M+` (with CoreWeave ramping), SBC % of revenue should fall toward `10%–12%`, allowing `FCF − SBC` to turn positive; capped calls protect dilution up to `$33.76` (`> 3x` current `$10.45` price). *Bearish* — Persistent `6%–10%` annual share dilution erodes per-share intrinsic value even if top-line grows `30%+`.
- **Next-Quarter Metric**: Require `SBC / Revenue < 15%` and YoY basic/diluted share growth `< 5%` in FY2027, plus tracking warrant contra-revenue amortization from CoreWeave.

### Red Flag 4: Balance Sheet Transformation & Customer Concentration (CoreWeave)
- **Observed Fact**: Between Dec 31, 2025 and Sep 30, 2026, total liabilities jumped from `$108.6M` to `$346.3M` (`$194.5M` net long-term convertible debt + `$67.6M` non-current leases + `$79.0M` current liabilities), while cash/marketable securities rose to `$230.2M`. Meanwhile, the `$335.1M` CoreWeave agreement represents nearly `2x` Backblaze's entire FY2026 revenue.
- **Mechanism**: Backblaze levered up with 0% converts to pre-fund massive AI storage capacity for CoreWeave and neoclouds, shifting from a fragmented 500,000-customer SMB base toward concentrated hyperscale/neocloud CapEx commitments.
- **Benign vs. Bearish**: *Benign* — Zero-coupon 5-year converts (`2031` maturity) carry no cash interest burden and `$230.2M` cash provides ample liquidity to fund contracted growth without distressed equity raises. *Bearish* — If CoreWeave (itself a highly levered AI neocloud) delays ramp or renegotiates, Backblaze is left holding `$194.5M` in debt + lease commitments and newly built storage capacity.
- **Next-Quarter Metric**: Track CoreWeave revenue ramp contribution, RPO growth (`$66.2M` at YE 2025 → updated Q4 2026 RPO), and cash burn rate from the `$230.2M` cash pile.

## 5. Form 4 Insider Activity
- Top 10 recent Form 4 filings (`May 2026 – Nov 2026`, including `2026-11-23` accessions `0001924949-26-000005` and `0001857850-26-000004`, and `2026-08-24` / `2026-06-01` clusters) reflect routine RSU vesting/tax-withholding and scheduled insider sales following the 2026 stock rally, with no major open-market cluster buying signal.
