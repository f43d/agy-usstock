# US Equity Research Report Blueprint

Every `workspace/<TICKER>/report_v1.md` must include YAML front matter and follow this 8-section institutional structure.

## YAML Front Matter (Required)

```yaml
---
ticker: AAPL
company: Apple Inc.
sector: non_financial
period: FY2025 (10-K)
filing_date: 2025-10-31
price: 225.00
rating: Hold
conviction: Medium
quality_score: 78
---
```

## 8-Section Structure

1. **Executive Verdict & Investment Thesis**
   - Clear rating (`Strong Buy` / `Buy` / `Hold` / `Trim` / `Avoid`), current price, Market Cap, EV, and 3-sentence thesis.
   - **Thesis Invalidation Triggers**: 3 concrete, quantifiable metrics in the next 1–2 quarters that would disprove the thesis.
   - **KPI Snapshot Table**: Revenue (TTM), Operating Margin, True FCF (`FCF − SBC`), ROIC vs. WACC, Piotroski F-Score, Reverse DCF Implied Growth.

2. **Empirically Validated Quality Scorecard**
   - Table summarizing: Piotroski F-Score (0–9, with component breakdown), Beneish M-Score (vs. −1.78 threshold), Sloan Accruals Ratio, Gross Profitability (Novy-Marx), `FCF − SBC` Conversion (`FCF_ex_SBC / Net Income`), and ROIC − WACC Spread.

3. **Business & Revenue Quality**
   - Multi-year revenue & margin trajectory (FY and recent quarters).
   - Organic vs. M&A growth, segment/geographic mix shifts, pricing vs. volume drivers from MD&A (Item 7 / Item 2).

4. **Cash Flow, SBC & Capital Allocation Audit**
   - OCF → CapEx → Reported FCF → **Less SBC** → **True FCF (`FCF − SBC`)**.
   - SBC as % of Revenue and OCF; diluted share count trend (net buyback yield vs. dilution).
   - Capital deployment breakdown: R&D, CapEx, M&A, Buybacks, Dividends.

5. **Balance Sheet, Debt Wall & Forensic Red Flags**
   - Cash & marketable securities vs. Total Debt (including operating/finance leases), Net Debt / EBITDA, Interest Coverage.
   - Debt maturity schedule (next 1–3 years), off-balance-sheet commitments, Form 4 insider buying/selling summary.
   - Any red flags presented strictly in 4-part format: **Fact → Mechanism → Benign vs. Bearish → Next-Quarter Check**.

6. **Peer Comparison Matrix & Relative Valuation**
   - Side-by-side table vs. 3–5 US sector peers (Forward P/E, EV/EBITDA, EV/EBIT, FCF Yield, Operating Margin, Revenue Growth).

7. **Reverse DCF & Market-Implied Expectations**
   - Using the deterministic Reverse DCF output from `verified_metrics.json`: what 5-year FCF growth rate is the market currently pricing in at today's Enterprise Value and WACC (anchored to FRED 10Y Treasury)?
   - Bull / Base / Bear scenario sensitivity table.

8. **Technical Appendix**
   - Accounting identity verification summary (`PASS`/`FAIL` from `verified_metrics.json`).
   - Exact SEC filing citations (accession numbers / filing dates) and market data timestamp.
   - Mandatory Audit Disclosure:
     > This audit uses a deterministic verification script (`check_us_numbers.py`) plus a same-family/different-model read-only auditor (Pro lead vs. Flash auditor), not a cross-vendor audit.
   - Educational research disclaimer (not investment advice).
