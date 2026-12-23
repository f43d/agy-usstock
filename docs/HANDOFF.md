# Handoff — agy-usstock

Current state only — permanent conventions live in `AGENTS.md`.

## Current state (2026-12-23)

- Default output mode is **Traditional Chinese (`f43d/agy-zhangstock` v1.1 standard)** 4-format delivery (`PDF`, `HTML`, `NotebookLM MD`, `report_zh_v1.md` / `charts_zh_v1.json`) via `scripts/build_us_report.py --ticker <TICKER>`.
- Completed and applied the **`$0` Upgrade Pack**:
  - `fetch_edgar.py` (`edgartools >= 6.7.0` compatible, `vendor_non_trade_receivables`, Note 6/8/14, `LongTermNotesPayable` / `NotesPayableCurrent`).
  - `fetch_us_market.py` + `verify_us_financials.py` (4-tier live 10Y Treasury fallback via Yahoo `^TNX`, automated peer `EV/EBIT`, `FCF Yield`, medians & `0–100` target percentiles).
  - `blind_metrics.py` (Phase 2A Chicago Booth Blinded Numeric Pass) + `.agents/agents/{us-bull.md,us-bear.md,us-risk-manager.md}` (Phase 2.5 2-round adversarial debate & adjudication).
- Completed and audited full FY2026 coverage for two US equities:
  - **AAPL**: `Hold`, `88/100`, `AUDIT_VERDICT: PASS` (deliverables archived in Google Drive `US-Stocks/AAPL/FY2026/`).
  - **ORCL**: `Hold`, `64/100` (`58/100` blinded → `64/100` post-debate), `AUDIT_VERDICT: PASS` (deliverables built in local `output/`, pending Google Drive archive upload).
- Configured **Option 1 (Hybrid Storage)**: plain-text cache (`workspace/<TICKER>/`, `companies/<TICKER>/stance.md`) stays in GitHub; binary deliverables (`PDF`, `HTML`) stay gitignored and archive to Google Drive `US-Stocks/<TICKER>/<period>/` (root ID `1mN4xr9SCTFdfhXlsl0IqIWb7xTckeoO7`).

## Open items

- Upload local `output/ORCL_2026全年_us_zh_report.pdf`, `output/ORCL_2026全年_us_zh_report.html`, and `output/ORCL_甲骨文公司_2026全年_持有觀察_64分.md` to Google Drive `US-Stocks/ORCL/FY2026/`.
- Revisit **AAPL** after Q1 FY2027 earnings (watch 45%–46% gross margin guide, `DIO` normalization from 21.6 days, and Note 6 intangibles breakdown).
- Revisit **ORCL** after Q3 FY2027 earnings (watch H2 FCF burn narrowing from `-$24.4B` Q2 toward `-$5B` H2 guide, S&P `BBB-` floor, RPO `≥ $638B`, software support `≥ -2%`, GAAP operating margin `≥ 32%`).
