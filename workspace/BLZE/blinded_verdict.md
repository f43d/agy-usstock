# Chicago Booth Blinded Numeric Verdict (`ANONYMIZED_US_EQUITY`)

> **Methodology**: Completed strictly from `blinded_metrics.json` prior to reading MD&A, footnotes, or market news.

## 1. Financial Trajectory (`Year T-3` → `Year T`)
- **Top-Line Growth**: Steady compounding from `$85.16M` (`Year T-3`) → `$102.02M` (`Year T-2`) → `$127.63M` (`Year T-1`) → `$145.84M` (`Year T`, `+14.27%` YoY). Peer-comparison table also indicates latest revenue growth accelerating to `25.5%` (50th percentile vs. peer median `24.9%`).
- **Inflection in Profitability**: Gross margin expanded dramatically from `48.87%` (`Year T-2`) to `54.33%` (`Year T-1`) and `60.89%` (`Year T`, `+6.56 pp` YoY). Operating margin improved from `-56.76%` (`Year T-2`) to `-36.27%` (`Year T-1`) and `-16.20%` (`Year T`), cutting GAAP operating loss by `48.97%` YoY (`-$46.29M` → `-$23.62M`) and GAAP net loss by `47.23%` YoY (`-$48.53M` → `-$25.61M`). Reported EBITDA crossed into positive territory (`$1.97M`).
- **Cash Flow & Working Capital Drift**: OCF jumped `+88.28%` YoY to `$23.54M`, pushing Reported FCF to `$18.85M` (`12.93%` margin). However, `FCF − SBC` remains negative at `-$7.59M` (`-5.20%` margin), though narrowed by `57.46%` YoY. Working capital shows mild receivable expansion: `DSO` rose from `3.7` days (`Year T-3`) and `5.2` days (`Year T-1`) to `8.7` days (`Year T`, `DSRI = 1.664`), while `DPO` compressed from `29.0` to `10.2` days, narrowing the negative Cash Conversion Cycle from `-25.3` days to `-1.5` days.

## 2. Earnings & Cash Quality
- **Piotroski F-Score**: `6 / 9` (`Neutral (4-6)`). Passes operating momentum and margin/turnover checks (F2, F3, F4, F5, F8, F9), but fails profitability (F1: negative ROA), liquidity momentum (F6: current ratio edged down `1.10x` → `1.07x`), and dilution discipline (F7: diluted shares expanded `+29.09%` YoY).
- **Beneish M-Score & Sloan Accruals**: M-Score is `-2.96` (`NORMAL`, well below `-1.78`) and Sloan Accruals is `-27.28%` (`NORMAL`). The negative accrual profile is driven by OCF (`$23.54M`) exceeding GAAP Net Income (`-$25.61M`) by `$49.15M` due to non-cash SBC and D&A—not earnings inflation—though `DSRI = 1.664` warrants unblinded verification.
- **SBC Burden (Critical Red Flag)**: `SBC` was `$26.44M` in `Year T` (`18.13%` of revenue; `112.28%` of OCF, triggering `sbc_ocf_red_flag = true`). Unadjusted OCF and Reported FCF substantially overstate true owner earnings.

## 3. Capital Allocation & Economic Moat
- **ROIC vs. WACC**: `ROIC` is `-32.59%` against a high `12.9%` WACC (`beta = 1.63`, `10Y Rf = 5.03%`), yielding a `-45.49 pp` spread. Encouragingly, `ROIIC` reached `+101.27%` and Novy-Marx Gross Profitability climbed from `28.77%` (`Year T-3`) to `46.29%` (`Year T`), pointing to strong unit economics once scale absorbs fixed OpEx.
- **CapEx Anomaly**: `CapEx / D&A` is extraordinarily low at `0.18x` (`$4.69M` cash CapEx vs. ~`$25.6M` D&A). For an infrastructure-heavy business, this strongly suggests hardware additions are funded off-investing-cash-flow (e.g., finance leases) or via capitalized internal-use software.
- **Balance Sheet & Dilution**: As of `Year T`, the balance sheet held net cash (`$51.38M` cash & ST investments vs. `$25.42M` debt incl. leases; `net_debt = -$25.96M`) with `0%` goodwill/intangibles. However, cumulative share dilution is severe (`31.66M` → `56.21M` diluted shares over 3 years; `+29.09%` YoY), with minimal buyback offset (`$1.98M`).

## 4. Valuation & Expectations Risk
- At `$0.66B` Market Cap and `$0.717B` EV, valuation sits in the middle of peers on Forward P/E (`33.71x` vs. peer median `34.44x`, P50) and Reported FCF Yield (`2.85%` vs. peer median `3.49%`, P50), but lags peers sharply on GAAP operating margin (`-16.2%` vs. `+11.7%` median, P10).
- On **True FCF (`FCF − SBC`)**, yield is `-1.15%` (`-6.18 pp` below the `5.03%` 10Y Treasury).
- **Reverse DCF**: Even using *Reported* FCF (`$18.85M`, ignoring SBC and lease principal payments), the current EV prices in a **39.35% 5-year FCF CAGR** at `12.9%` WACC (`2.5%` terminal growth). Expectations are demanding and leave minimal margin of safety if growth slows or true capex/lease outflows rise.

## 5. Blinded Preliminary Stance
- **Preliminary Numeric Rating**: **Expensive** (operating inflection is real, but negative `FCF − SBC`, heavy share dilution, `-45.49 pp` ROIC−WACC spread, and `39.35%` implied 5-year FCF CAGR demand proof of sustainable profitable scaling).
- **Blinded Numeric Quality Score**: **54 / 100**

### Three Mandatory Forensic Questions for Unblinded MD&A & Footnotes
1. **The `0.18x` CapEx/D&A Paradox & True Cash Burn**: Why is cash CapEx (`$4.69M`) only a fraction of D&A? How much hardware/infrastructure CapEx is financed via finance leases (principal repayments in Financing Cash Flow) and capitalized internal-use software, and what is true FCF after both lease principal repayments and SBC?
2. **Share Dilution (`+29.09%` YoY) & Balance Sheet Evolution**: What drove the massive share count expansion between `Year T-3` and `Year T`, and have there been any post-`Year T` capital raises (e.g., convertible notes or credit facility amendments) that alter the net cash/debt picture and future dilution overhang?
3. **DSRI Spike (`1.664`) & Market's `39.35%` FCF CAGR Expectation**: Is the rise in `DSO` (`5.2` → `8.7` days) caused by a benign upmarket shift to enterprise/invoice-billed contracts, and what concrete post-`Year T` revenue acceleration or pricing catalyst explains why the market is pricing in nearly `40%` annual FCF compounding?
