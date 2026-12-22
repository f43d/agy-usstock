# Changelog

All notable user-facing changes to `agy-usstock` are documented here.

## [2026-12-22]

### Added
- **Default Traditional Chinese 4-Format Report Output (v1.1 Standard, ported from `f43d/agy-zhangstock`)**:
  - Added `assets/theme.css`, offline `assets/echarts.min.js`, `references/us-style-standard.md`, and `scripts/build_us_pdf_report.py`.
  - Updated `scripts/build_us_report.py` to produce A4 PDF, self-contained ECharts SVG HTML, and NotebookLM Markdown from `report_zh_v1.md` + `charts_zh_v1.json` by default (`--legacy-en` preserved for English HTML).
  - Updated `scripts/check_us_numbers.py` to auto-detect `report_zh_v1.md` and match Traditional Chinese units (`億美元`, `倍`, `天`, `US$`).
- **AAPL FY2026 Full Institutional Report**: Committed audited 11-page Traditional Chinese A4 PDF, HTML, NotebookLM MD, workspace forensic artifacts, and `companies/AAPL/stance.md`.
- **`call-it-a-day` Routine (inherited from `f43d/antigravity-scaffold`)**: Added `.agents/skills/call-it-a-day/SKILL.md`, `scripts/end-of-day.py`, `docs/sessions/`, `docs/DECISIONS.md`, `docs/HANDOFF.md`, and `CHANGELOG.md`.
