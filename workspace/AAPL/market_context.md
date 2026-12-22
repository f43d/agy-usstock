# AAPL (Apple Inc.) — Market Context, Peer Valuation & Post-Filing Catalysts

**As-of Timestamp:** `2026-12-22T15:14:09Z`  
**Sources:** `workspace/AAPL/market_context.json` (`yfinance`), `workspace/AAPL/verified_metrics.json` (deterministic verification against FY2026 Form 10-K filed `2026-11-03`), SEC EDGAR, Apple Newsroom, and sell-side/industry disclosures.

---

## 1. Market Snapshot & Trailing Performance

| Metric | Value | Source / Notes |
|---|---|---|
| **Share Price** | **$343.07** | `market_context.json` (`2026-12-22`) |
| **52-Week Range** | **$243.42 – $360.83** | Current price is `4.92%` below 52W high |
| **Market Capitalization** | **$4,985.56B** ($4.99T) | `market_context.json` / `verified_metrics.json` |
| **Enterprise Value (EV)** | **$5,007.91B** ($5.01T) | `market_context.json` / `verified_metrics.json` |
| **Beta** | **1.071** (`1.07` used in WACC) | `market_context.json` / `verified_metrics.json` |
| **Trailing Returns (1M / 3M / 6M / 1Y)** | **+0.15% / +1.87% / +17.25% / +27.05%** | Best 1Y performer among peer group |
| **Dividend Yield** | **~0.32%–0.33%** | `$0.27/sh` quarterly (`$1.08` ann.); `market_context.json` `dividend_yield_pct: 33.0` reflects bps |

---

## 2. Deterministic Valuation, WACC & Reverse DCF (`verified_metrics.json`)

All capital-cost, spread, and valuation figures below are deterministically computed by `scripts/verify_us_financials.py` from FY2026 audited 10-K fundamentals (`Revenue $478.834B`, `EBIT $158.063B`, `EBITDA $171.486B`, `FCF reported $136.056B`, `FCF ex-SBC $122.267B`, `ROIC 88.41%`) and `market_context.json`.

| Valuation & Capital Efficiency Metric | Verified Value | Interpretation |
|---|---|---|
| **Risk-Free Rate (10Y US Treasury)** | **4.25%** *(script fallback)* | FRED `DGS10` fetch timed out; **note live 10Y Treasury settled at 5.02% on Dec 21, 2026** (Forbes/YCharts) |
| **Cost of Equity ($K_e$)** | **9.61%** | CAPM with `Rf = 4.25%`, `Beta = 1.07`, `ERP = 5.0%` |
| **After-Tax Cost of Debt** | **4.77%** | Effective tax rate `16.99%` (FY2026) |
| **WACC** | **9.52%** | ~98% equity weight at `$4.99T` market cap |
| **ROIC − WACC Spread** | **+78.89 pp** | Exceptional capital efficiency (`88.41%` ROIC vs. `9.52%` WACC) |
| **EV / EBIT (FY2026)** | **31.68x** | Premium operating multiple |
| **EV / EBITDA (FY2026)** | **29.20x** | Highest in Mega-Cap Tech peer group |
| **EV / FCF (Reported)** | **36.81x** | `2.73%` reported FCF yield |
| **EV / FCF (Ex-SBC)** | **40.96x** | `2.45%` FCF ex-SBC yield (`$122.267B` FCF ex-SBC) |
| **FCF (Ex-SBC) Yield vs. 10Y Treasury** | **−1.80 pp** | Negative equity cash-yield spread vs. `4.25%` Rf (`~−2.57 pp` vs. live `5.02%` 10Y yield) |
| **Reverse DCF Implied 5Y FCF CAGR (Reported)** | **25.70%** | 5Y horizon, `2.5%` terminal growth, `9.52%` WACC |
| **Reverse DCF Implied 5Y FCF CAGR (Ex-SBC)** | **28.63%** | Market prices in near-29% annual FCF-ex-SBC compounding |

> **Macro Sensitivity Note:** Because FRED `DGS10` timed out during fetch, `verified_metrics.json` uses the deterministic `4.25%` fallback risk-free rate. On **Dec 21, 2026**, the actual 10-year US Treasury yield closed at **5.02%** (`+77 bps` higher, driven by persistent inflation and markets pricing ~85% odds of a Jan 2027 Fed hike per Trading Economics / Forbes). At a `5.02%` risk-free rate, Apple's WACC would rise toward `~10.29%`, further widening the negative FCF-yield spread and raising the Reverse DCF growth hurdle above `28.63%`.

---

## 3. Peer Valuation Comparison Matrix (`market_context.json`)

| Ticker | Company | Price ($) | MCap ($B) | EV ($B) | Trailing P/E | Forward P/E | EV/EBITDA | EV/Rev | P/B | Op. Margin | Rev. Growth (yfinance) | 1Y Return |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **AAPL** | **Apple Inc.** | **343.07** | **4,985.56** | **5,007.91** | **38.20x** | **32.45x** | **29.20x** | **10.46x** | **44.48x** | **33.01%** | **11.7%** | **+27.05%** |
| MSFT | Microsoft | 460.43 | 3,419.28 | 3,476.26 | 24.03x | 19.00x | 16.90x | 10.03x | 7.27x | 47.10% | 18.8% | -4.26% |
| GOOGL | Alphabet | 287.76 | 3,537.72 | 3,470.48 | 14.89x | 18.69x | 18.71x | 7.37x | 5.36x | 33.32% | 24.7% | -6.86% |
| AMZN | Amazon.com | 270.91 | 2,929.39 | 3,106.05 | 21.90x | 24.78x | 16.91x | 3.90x | 4.77x | 13.09% | 12.1% | +18.60% |
| META | Meta Platforms | 726.57 | 1,857.28 | 1,879.25 | 24.79x | 20.43x | 16.17x | 7.78x | 6.82x | 37.78% | 26.1% | +10.20% |
| **Peer Median (ex-AAPL)** | — | — | **3,174.33** | **3,288.27** | **22.97x** | **19.72x** | **16.91x** | **7.58x** | **6.09x** | **35.55%** | **21.8%** | **+2.97%** |

### Valuation Percentile Assessment
- **100th Percentile (Most Expensive) Across Every Multiple:** AAPL trades at the highest Trailing P/E (`38.20x` vs. `22.97x` peer median, a `+66%` premium), highest Forward P/E (`32.45x` vs. `19.72x`, `+65%` premium), highest EV/EBITDA (`29.20x` vs. `16.91x`, `+73%` premium), and highest EV/Revenue (`10.46x` vs. `7.58x`, `+38%` premium).
- **Growth vs. Multiple Divergence:** Despite commanding the richest valuation in the group, AAPL exhibits the lowest yfinance trailing revenue growth (`11.7%` vs. `21.8%` peer median; FY2026 annual YoY was `15.06%`) and mid-pack operating margin (`33.01%` vs. `35.55%` peer median). Its `1Y` share gain (`+27.05%`) reflects defensive Mega-Cap rotation away from AI-capex-heavy hyperscalers rather than superior top-line acceleration.

---

## 4. Post-Filing Catalysts (Since FY2026 10-K on `2026-11-03`)

### A. Q4 FY2026 Results & Q1 FY2027 Guidance (`2026-11-02`)
- **Q4 FY2026 Beat:** Revenue rose `12%` YoY to **$114.48B** (iPhone `$57.583B`, September-quarter record; Services all-time high) and diluted EPS rose `14%` YoY to **$2.10** (net income `$30.711B`). Gross margin printed **47.9%**, aided by a **~1 percentage point** (`+$0.05` EPS) benefit from tariff refunds (*Apple Form 8-K / Newsroom, Nov 2, 2026*).
- **Q1 FY2027 (December Holiday Quarter) Guidance:** Management guided for **+7% to +10% YoY** revenue growth (implying a record `~$153.8B–$158.1B` off Q1 FY26's `$143.76B`), above pre-call Street consensus (`~$152.75B`). However, **gross margin guidance of 45%–46%** disappointed relative to `46.3%` consensus and Q4's `47.9%`, as CFO Kevan Parekh and CEO John Ternus (who succeeded Tim Cook on `2026-09-01` per Form 8-K/A) flagged **"unprecedented" memory/DRAM cost inflation** alongside the non-repeat of tariff refunds (*Q4 FY26 Earnings Call Transcript, Nov 2, 2026; Driven.ai, Dec 12, 2026*).

### B. Post-Filing SEC Filings (`8-K` & `Form 4`)
- **$7.5B Multi-Tranche Debt Offering (`2026-11-09`):** Per Form 8-K (`0001140361-26-042798`), Apple closed a `$7.5B` senior unsecured notes issuance across seven series maturing 2028–2036 (`$500M` FRN due 2028, `$750M` FRN due 2029, `$1.0B` 4.650% due 2028, `$1.0B` 4.750% due 2029, `$1.0B` 4.900% due 2031, `$1.25B` 5.100% due 2033, and `$2.0B` 5.350% due 2036) for general corporate purposes including buybacks and dividends (*SEC EDGAR, Nov 9, 2026*).
- **Insider Form 4 Activity (`Nov–Dec 2026`):** Notable open-market sales post-10-K included COO Sabih Khan (`55,000` shares, `$19.22M`, Nov 25 / filed Nov 30) and Director Arthur D. Levinson (`36,792` shares, `$12.96M`, Nov 16 / filed Nov 18), alongside scheduled sales by SVP/GC Jennifer Newstead (`raw_edgar.json`).

### C. Product Cycle, Apple Intelligence & China Demand
- **iOS 27.3 & Mainland China AI Launch (`2026-12-14` to `2026-12-15`):** Apple shipped iOS 27.3 / iPadOS 27.3 / macOS 27.3, rolling out expanded Siri AI features (including Photos upgrades) globally and officially launching **Apple Intelligence in mainland China** powered by **Alibaba's Qwen / Tongyi Wanxiang** models after securing MIIT regulatory approvals (*Apple Newsroom, Dec 14, 2026; Apple Support, Dec 14, 2026; MLQ.ai, Dec 15, 2026*).
- **China Smartphone Positioning:** Despite broader macro weakness (China Double 11 smartphone sales fell `17%` YoY, with Apple down `8%` YoY yet still ranked **No. 1** per *Counterpoint Research, Nov 25, 2026*), *Smart Analytics Global* (`Nov 1, 2026`) projected Apple to capture a record **27% China market share (#1)** in Q4 2026 on iPhone 18 Pro/Pro Max and foldable iPhone Duo demand plus the December localized AI rollout.

### D. Supply Chain, Memory Costs & Tariff Landscape
- **$8.5B Micron US Memory Commitment (`2026-12-16`):** Apple and Micron announced `~$8.5B` in direct financial commitments for US-made LPDDR5X (`1-alpha` node) memory at Micron's Manassas, Virginia fab for Apple's in-house 5G cellular modems. While advancing domestic silicon reshoring, **production begins in 2028** (`~$2.8B/yr` through beyond 2030), offering **no relief to FY2027 DRAM/NAND cost pressure** (*Apple Newsroom & Micron IR, Dec 16, 2026; Futurum Group, Dec 17, 2026*).
- **Tariff Refunds & India Supply Chain:** Following the US Supreme Court's Feb 2026 invalidation of IEEPA emergency tariffs and Court of International Trade refund orders (under government appeal as of Dec 14, 2026 per *GRBA Consulting, Dec 15, 2026*), Apple captured `~1 ppt` gross margin benefit in Q4 FY26. Meanwhile, India-assembled US-bound iPhones remain duty-free under smartphone exclusions and bilateral US-India trade assurances (*TIKR, Dec 22, 2026*).

### E. Regulatory & Antitrust Overhang
- **DOJ Monopolization Suit:** Remains active with no settlement reached in 2026 (*White & Case, Dec 15, 2026*).
- **Google TAC Appeal:** While the Google Search remedies decision allowed Google to continue default-search revenue-sharing (TAC) payments to Apple, the DOJ is appealing to the D.C. Circuit for stricter remedies (*AppleInsider, Feb 4, 2026; Courthouse News, Jul 29, 2026*).
- **EU Digital Markets Act (DMA):** Apple transitioned EU developers to unified business terms effective `2026-10-01` (eliminating the Core Technology Fee), but on `2026-11-23` Mozilla, Shopify, and EU business groups urged the European Commission to open formal DMA proceedings over iOS third-party browser engine restrictions (*Revera Legal, Nov 23, 2026; Apple Developer Support*).

---

## 5. Street Consensus & Bull vs. Bear Debate

- **Consensus Price Targets:** S&P Global / StockAnalysis (`Dec 11, 2026`) reports an average 12-month target of **$349.41** across 44 analysts (range **$250–$425**); TipRanks 3-month targets average **$342.95** across 28 analysts—implying essentially **0%–2% upside** from `$343.07`, with an unusually polarized spread including **6 Sell ratings** (*PrimeXBT, Dec 11, 2026*).
- **Bull Case:**
  1. Multi-year upgrade cycle driven by iPhone 18, foldable iPhone Duo, and expanding Apple Intelligence (`iOS 27.3` Siri AI + China Alibaba Qwen launch).
  2. Exceptional capital efficiency (`88.41%` ROIC, `9/9` Piotroski F-Score, `+$122.27B` FY26 FCF ex-SBC) and defensive safe-haven bid (`+27.05%` 1Y return vs. negative MSFT/GOOGL).
- **Bear Case:**
  1. Severe multiple expansion vs. fundamentals: `32.45x` forward P/E (and `~37x` on FY27E EPS of `$9.41`, `+4.8%` YoY per StockAnalysis) and `40.96x` EV/FCF ex-SBC require **28.63% 5Y FCF ex-SBC CAGR** in the Reverse DCF—far above consensus `8%–10%` top-line growth.
  2. Near-term gross margin headwinds (`45%–46%` Q1 FY27 guide vs. `47.9%` in Q4 FY26) from surging memory prices, rising 10Y Treasury yields (`~5.02%` live vs. `2.45%` FCF ex-SBC yield), and unresolved DOJ/Google TAC/EU DMA risks.
