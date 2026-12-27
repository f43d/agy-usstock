---
name: finalize-report
description: Optional Stage 2 of the split workflow — pulls a draft/<TICKER> branch prepared in Gemini Tasks (or another runner), runs the deterministic number gate, dispatches the isolated read-only us-auditor subagent, renders the 4-format Traditional Chinese A4 PDF/HTML/NotebookLM deliverables, checks visual density, updates stance.md, archives to Google Drive, and opens a PR. Triggered when the user says "Finalize <TICKER>" or "/finalize-report <TICKER>".
---

# Finalize US Stock Report (Optional Split Workflow — Stage 2)

> **When to use:** Only when Stage 1 (`DRAFT_SOP.md`) has already pushed `workspace/<TICKER>/` to `draft/<TICKER>` (e.g., from Gemini Tasks). For single-stock full runs, use `"Analyze US stock <TICKER>"` instead.
> **Recommended Antigravity UI model:** `Gemini Helium (Medium)` to minimize quota burn while preserving full D4 audit independence and exact A4 PDF fidelity.

## Trigger

- `"Finalize <TICKER>"` / `"/finalize-report <TICKER>"` / `"Finalize draft/<TICKER>"`

---

## Execution Steps (Phase 4 & Phase 5 Only)

1. **Fetch & Checkout Draft Branch:**
   ```bash
   git fetch origin
   git checkout draft/<TICKER>
   git pull --ff-only origin draft/<TICKER>
   ```
   Confirm `workspace/<TICKER>/verified_metrics.json`, `workspace/<TICKER>/report_zh_v1.md`, and `workspace/<TICKER>/charts_zh_v1.json` exist. If any required draft artifact is missing, report the exact missing files and stop.

2. **Phase 4A — Deterministic Number Gate:**
   ```bash
   python3 scripts/check_us_numbers.py --ticker <TICKER>
   ```
   Inspect `workspace/<TICKER>/number_check.md`.

3. **Phase 4B — Independent Read-Only Audit (`us-auditor`):**
   - Dispatch `us-auditor` (`TypeName: "us-auditor"`, `Model: "flash"`, strictly read-only, fresh isolated context).
   - Save its verbatim audit output to `workspace/<TICKER>/audit_report.md`.

4. **Phase 4C — Build 4-Format Deliverables & Visual Density Check:**
   ```bash
   python3 scripts/build_us_report.py --ticker <TICKER>
   ```
   Verify:
   - `output/<TICKER>_<period>_us_zh_report.pdf` (A4 institutional PDF)
   - `output/<TICKER>_<period>_us_zh_report.html` (self-contained HTML with ECharts SVG)
   - `output/<TICKER>_<公司>_<period>_<rating>_<score>分.md` (NotebookLM Markdown)
   - Zero tofu/missing CJK glyphs, crisp SVG charts, average bottom blank `≤ 18%`, max single-page blank `≤ 35%`.

5. **Revision Loop (max 2 rounds):**
   - If `number_check.md`, `us-auditor`, or visual pagination flags any `BLOCKER`, fix `workspace/<TICKER>/report_zh_v1.md` or `workspace/<TICKER>/charts_zh_v1.json`, re-run `check_us_numbers.py` and `build_us_report.py`, and re-dispatch `us-auditor` until `AUDIT_VERDICT: PASS`.

6. **Phase 5 — Stance Update, Hybrid Archival & PR:**
   - Update `companies/<TICKER>/stance.md` with date, price, rating, key metrics, and next-quarter invalidation triggers from `risk_verdict.md`.
   - If `gdrive` CLI is connected, upload `PDF`, `HTML`, and `NotebookLM MD` to Google Drive `US-Stocks/<TICKER>/<period>/` (`US-Stocks` root folder ID `1mN4xr9SCTFdfhXlsl0IqIWb7xTckeoO7`). If disconnected, degrade gracefully and keep local `output/`.
   - Commit updated `workspace/<TICKER>/`, `companies/<TICKER>/stance.md`, and NotebookLM `.md` (`output/*.pdf` and `output/*.html` stay gitignored), push `draft/<TICKER>`, and open a PR into `main`.
   - Present a concise executive summary with all 4 deliverable paths, Google Drive link (if uploaded), audit verdict, and 3–5 next-quarter metrics to watch.
