# Handoff — agy-usstock

Current state only — permanent conventions live in `AGENTS.md`.

## Current state (2026-12-22)

- Default output mode upgraded to **Traditional Chinese (`f43d/agy-zhangstock` v1.1 standard)** 4-format delivery (`PDF`, `HTML`, `NotebookLM MD`, `report_zh_v1.md` / `charts_zh_v1.json`) via `scripts/build_us_report.py --ticker <TICKER>`.
- Completed and audited full FY2026 **AAPL** analysis (`Hold`, `88/100`, `AUDIT_VERDICT: PASS`).
- Configured **Option 1 (Hybrid Storage)**: plain-text cache (`workspace/<TICKER>/`, `companies/<TICKER>/stance.md`) stays in GitHub for incremental quarterly reruns & cross-harness portability; binary deliverables (`PDF`, `HTML`, `NotebookLM MD`) archive to Google Drive `US-Stocks/<TICKER>/<period>/` (root ID `1mN4xr9SCTFdfhXlsl0IqIWb7xTckeoO7`, AAPL FY2026 uploaded & folder attached to project resources).
- Inherited `call-it-a-day` routine (`.agents/skills/call-it-a-day/SKILL.md`, `scripts/end-of-day.py`, `docs/sessions/`, `docs/DECISIONS.md`, `CHANGELOG.md`) from `f43d/antigravity-scaffold`.

## Open items

- Patch `scripts/fetch_edgar.py` for `edgartools` `6.7.0` API changes (`EntityFacts._facts` and 10-K/10-Q section access) before running the next US ticker.
- Add a secondary live 10Y Treasury yield fallback when FRED `DGS10` times out.
- Revisit AAPL after Q1 FY2027 earnings (watch 45%–46% gross margin guide, `DIO` normalization from 21.6 days, and Note 6 intangibles breakdown).
