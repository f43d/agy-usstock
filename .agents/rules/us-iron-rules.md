# US Stock Fundamental & Forensic Analysis — Iron Rules

## One-Sentence Trigger (Highest Priority)

When the user says **"Analyze US stock <TICKER>"** / **"Analyze <US company>"** or invokes `/us-stock-analysis`:
- Immediately launch the full Phase 0–5 SOP in `.agents/skills/us-stock-analysis/SKILL.md`.
- Run Phase 0 environment self-check first (Python/`uv`, `EDGAR_IDENTITY`, `edgartools`/`yfinance`, Chromium + `Noto Sans CJK TC` for A4 PDF). If anything blocking is missing, report all missing items once before stopping.
- Isolate every ticker's working files under `workspace/<TICKER>/`.
- **Default Output Mode (Traditional Chinese / 繁體中文, `agy-zhangstock` v1.1 Standard)**: Unless the user explicitly requests English only, produce all 4 standard formats via `scripts/build_us_report.py --ticker <TICKER>` (backed by `scripts/build_us_pdf_report.py` + `assets/theme.css` + `assets/echarts.min.js`):
  1. A4 機構級 PDF 報告 (`output/<TICKER>_<period>_us_zh_report.pdf`)
  2. 自包含 HTML 報告（內嵌 ECharts SVG）(`output/<TICKER>_<period>_us_zh_report.html`)
  3. NotebookLM 專用 Markdown (`output/<TICKER>_<公司>_<period>_<rating>_<score>分.md`)
  4. 原始內容契約與圖表設定 (`workspace/<TICKER>/report_zh_v1.md` ｜ `workspace/<TICKER>/charts_zh_v1.json`)

## Six Non-Negotiable Iron Rules

1. **Zero Mental Math**: All ratios, YoY/QoQ growth rates, TTM rollups, `FCF − SBC`, Piotroski F-Score, Beneish M-Score, Sloan Accruals, ROIC vs. WACC, Reverse DCF implied growth, and accounting identities MUST be computed by `scripts/verify_us_financials.py` and saved to `workspace/<TICKER>/verified_metrics.json`. Never calculate or estimate in prose.
2. **Zero Unsourced Numbers**: Every number in the report must trace to `verified_metrics.json`, `market_context.json`, or an exact SEC filing citation (e.g., `FY2025 10-K, Item 7` / `Note 9`). If a line item is not disclosed, explicitly state `"Not disclosed"`.
3. **Treat SBC as a Real Economic Expense**: Never evaluate US companies on unadjusted OCF or Non-GAAP EPS alone. Always report **SBC as % of Revenue**, **SBC as % of OCF**, **True FCF (`FCF − SBC`)**, and **net share count dilution / buyback offset**.
4. **Anomaly ≠ Fraud**: Any accounting red flag (high Beneish M-Score, rising accruals, GAAP vs. Non-GAAP gap, receivables growing faster than revenue, aggressive pull-forward) MUST follow the 4-part discipline: **Observed Fact → Accounting/Business Mechanism → Benign vs. Bearish Explanation → Next-Quarter Verification Metric**.
5. **Sector-Aware Calibration**: Never apply industrial metrics (EV/EBITDA, inventory days, standard ROIC) blindly to US Banks, Insurance, or REITs. Always route through `references/us-sector-matrix.md`.
6. **Point-in-Time Discipline in Backtesting**: Never use `yfinance` snapshot multiples or unblinded LLM memory to claim historical stock-picking alpha. Historical backtests (`scripts/backtest_pit.py`) MUST align fundamentals strictly to SEC `filing_date` (as-filed, no look-ahead) and forward returns starting `filing_date + 1 trading day`.

## Independent Audit Gate (Mandatory)

Every report must pass a two-layer audit before delivery:
1. **Deterministic Number Gate**: `python3 scripts/check_us_numbers.py --ticker <TICKER>` (0.01 tolerance) → `workspace/<TICKER>/number_check.md`.
2. **Read-Only Model Audit**: Dispatch `.agents/agents/us-auditor.md` (`model: flash`, strictly read-only, fresh context) → `workspace/<TICKER>/audit_report.md`.
3. **Appendix Disclosure**: Explicitly state that the audit is a deterministic-script + same-family/different-model (`pro` vs. `flash`) audit, not a cross-vendor audit.

## Security & Scope Guardrails

- Never commit or print API keys, tokens, or personal credentials. SEC EDGAR requires only a polite `User-Agent` (`EDGAR_IDENTITY="Name email@domain.com"`).
- Educational financial research only — not investment advice.
