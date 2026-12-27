# Changelog

All notable user-facing changes to `agy-usstock` are documented here.

## [2026-12-27]

### Added
- **Optional Split Workflow (`Draft` / `Finalize`)**: Added `DRAFT_SOP.md` (`Draft <TICKER>` for Gemini Tasks Web) and `.agents/skills/finalize-report/SKILL.md` (`Finalize <TICKER>` for Antigravity Phase 4–5 audit, A4 PDF build, and Drive archive), registered in `AGENTS.md`.

### Changed
- **Quota & Speed Optimizations**: Downgraded `us-bull` and `us-bear` from `pro` to `flash` (`models.yaml`, `.agents/agents/`, `SKILL.md`); parallelized Phase 1 (`us-extractor` + `us-market`) and Phase 3 (`charts_zh_v1.json` + `report_zh_v1.md`); moved Chromium PDF rendering (`build_us_report.py`) to run once after Phase 4 `us-auditor` passes.

## [2026-12-23]

### Added
- **`$0` Upgrade Pack**:
  - `scripts/fetch_edgar.py`: `edgartools >= 6.7.0` compatibility (`EntityFacts._facts`), `vendor_non_trade_receivables`, Note 6/8/14 extraction, and `LongTermNotesPayable` / `NotesPayableCurrent` debt capture.
  - `scripts/fetch_us_market.py` & `scripts/verify_us_financials.py`: 4-tier live 10Y Treasury fallback (Yahoo `^TNX`), automated peer `EV/EBIT` & `FCF Yield`, and deterministic peer medians + `0–100` percentile rankings.
  - `scripts/blind_metrics.py`: Phase 2A Chicago Booth Blinded Numeric Pass.
  - `.agents/agents/{us-bull.md,us-bear.md,us-risk-manager.md}`: Phase 2.5 2-round Bull vs. Bear Debate and Risk Manager adjudication.
- **ORCL FY2026 Full Institutional Report**: Completed audited 12-page Traditional Chinese A4 PDF, ECharts SVG HTML, NotebookLM MD, workspace forensic/debate artifacts, and `companies/ORCL/stance.md` (`Hold / 持有觀察`, `64/100`, `AUDIT_VERDICT: PASS`).

## [2026-12-22]

### Added
- **Default Traditional Chinese 4-Format Report Output (v1.1 Standard, ported from `f43d/agy-zhangstock`)**:
  - Added `assets/theme.css`, offline `assets/echarts.min.js`, `references/us-style-standard.md`, and `scripts/build_us_pdf_report.py`.
  - Updated `scripts/build_us_report.py` to produce A4 PDF, self-contained ECharts SVG HTML, and NotebookLM Markdown from `report_zh_v1.md` + `charts_zh_v1.json` by default (`--legacy-en` preserved for English HTML).
  - Updated `scripts/check_us_numbers.py` to auto-detect `report_zh_v1.md` and match Traditional Chinese units (`億美元`, `倍`, `天`, `US$`).
- **AAPL FY2026 Full Institutional Report**: Committed audited 11-page Traditional Chinese A4 PDF, HTML, NotebookLM MD, workspace forensic artifacts, and `companies/AAPL/stance.md`.
- **`call-it-a-day` Routine (inherited from `f43d/antigravity-scaffold`)**: Added `.agents/skills/call-it-a-day/SKILL.md`, `scripts/end-of-day.py`, `docs/sessions/`, `docs/DECISIONS.md`, `docs/HANDOFF.md`, and `CHANGELOG.md`.
