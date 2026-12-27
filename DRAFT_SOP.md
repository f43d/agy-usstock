# Optional Split Workflow — Stage 1: Draft Only (for Gemini Tasks / External Runners)

> **Optional Quota-Saving Mode:** For a single stock with normal Antigravity quota, use the standard all-in-one trigger (`"Analyze US stock <TICKER>"`) directly in Antigravity for simplest execution and maximum quality.
> Use this file **only** when you want to offload the token-heavy drafting phases (Phase 0–3) to **Gemini Tasks (Web)** or another runner, and then finish Phase 4–5 in Antigravity with **`Finalize <TICKER>`**.

## Trigger (in Gemini Tasks / Web)

> **`Draft <TICKER>`** or **`Draft US stock <TICKER>`** *(optional: add peers, e.g., `Draft NVDA, peers: AMD,AVGO,INTC,QCOM`)*

---

## Mandatory Pre-Read

Before doing any analysis, read these files in full:
1. `AGENTS.md`
2. `.agents/rules/us-iron-rules.md`
3. `.agents/skills/us-stock-analysis/SKILL.md`
4. `.agents/skills/us-stock-analysis/references/us-sector-matrix.md`
5. `.agents/skills/us-stock-analysis/references/us-style-standard.md`
6. `.agents/skills/us-stock-analysis/references/us-report-blueprint.md`

---

## Step-by-Step Execution (Phase 0 → Phase 3 Draft ONLY)

1. **Create & switch to draft branch:**
   ```bash
   git checkout -b draft/<TICKER>
   ```
   *(If `draft/<TICKER>` already exists locally or on `origin`, check it out and continue incrementally.)*

2. **Phase 0 & Phase 1 — SEC EDGAR Extraction & Deterministic Verification:**
   - Check if `workspace/<TICKER>/verified_metrics.json`, `workspace/<TICKER>/forensic_findings.md`, and `companies/<TICKER>/stance.md` already exist (incremental cache check).
   - Run `scripts/fetch_edgar.py --ticker <TICKER>` (uses `EDGAR_IDENTITY` env var or `--identity "Name email@domain.com"`; never commit personal emails or secrets) → writes `workspace/<TICKER>/raw_edgar.json` and `workspace/<TICKER>/filing_excerpts.md`.
   - Run `scripts/fetch_us_market.py --ticker <TICKER> --peers <PEER_LIST>` → writes `workspace/<TICKER>/market_context.json`.
   - Run `scripts/verify_us_financials.py --input workspace/<TICKER>/raw_edgar.json --market workspace/<TICKER>/market_context.json --output workspace/<TICKER>/verified_metrics.json`.
   - **Hard Gate:** Confirm all accounting identities (`Total Assets == Liabilities + Equity`, `OCF + ICF + FCF + FX == ΔCash`) are `PASS`. Never compute ratios, TTM rollups, WACC, or Reverse DCF in your head.

3. **Phase 2A — Chicago Booth Blinded Numeric Pass (Mandatory BEFORE reading MD&A):**
   - Run `python3 scripts/blind_metrics.py --ticker <TICKER>` → generates `workspace/<TICKER>/blinded_metrics.json` and `workspace/<TICKER>/blinded_prompt.md`.
   - Evaluate the anonymized numbers **before** reading `filing_excerpts.md` or `market_context.md`, and write the unbiased numeric verdict + 3 forensic questions to `workspace/<TICKER>/blinded_verdict.md`.

4. **Phase 2B — Forensic Deep-Dive & Market Context:**
   - Supplement `market_context.json` with post-filing 8-K catalysts, earnings call highlights, and consensus narrative → `workspace/<TICKER>/market_context.md`.
   - Read `verified_metrics.json`, `blinded_verdict.md`, `filing_excerpts.md`, and `us-sector-matrix.md` to write `workspace/<TICKER>/forensic_findings.md` (Piotroski F-Score, Beneish M-Score, Sloan Accruals, `FCF − SBC`, GAAP vs. Non-GAAP bridge, ROIC vs. WACC, debt maturity/leases, Form 4 insider patterns; 4-part red-flag discipline: Fact → Mechanism → Benign vs. Bearish → Next-Quarter Metric).

5. **Phase 2.5 — 2-Round Bull vs. Bear Debate & Risk Verdict:**
   - Draft `workspace/<TICKER>/bull_case.md` and `workspace/<TICKER>/bear_case.md` (Round 1 core thesis + Round 2 factual rebuttals, zero mental math).
   - Adjudicate both sides against `blinded_verdict.md` and Iron Rules #1–#4 → `workspace/<TICKER>/risk_verdict.md`.

6. **Phase 3 — Draft Traditional Chinese Content Contract & Chart Config:**
   - Strictly following `references/us-style-standard.md` and `references/us-report-blueprint.md`, write:
     - `workspace/<TICKER>/report_zh_v1.md`
     - `workspace/<TICKER>/charts_zh_v1.json` (heights strictly `{200, 240, 300}`, single Y-axis per grid, fixed palette).

7. **Pre-Handoff Deterministic Number Gate:**
   ```bash
   python3 scripts/check_us_numbers.py --ticker <TICKER>
   ```
   - Fix any numeric mismatches in `report_zh_v1.md` or `charts_zh_v1.json` until `check_us_numbers.py` reports `0` BLOCKERs.

8. **STOP Before PDF Rendering & Independent Audit — Commit & Push Draft Branch:**
   - Do **NOT** render PDF/HTML or perform the independent read-only `us-auditor` sign-off here (that happens in Stage 2 in Antigravity).
   - Commit all lightweight plain-text artifacts under `workspace/<TICKER>/` and push:
     ```bash
     git add workspace/<TICKER>/
     git commit -m "draft(<ticker>): complete Phase 0-3 forensic & report draft"
     git push -u origin draft/<TICKER>
     ```
   - Report back to the user that `draft/<TICKER>` is ready for **`Finalize <TICKER>`** in Antigravity.
