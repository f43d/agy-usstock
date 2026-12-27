# agy-usstock — US Equity Fundamental & Forensic Analysis Suite (Antigravity Native)

A standalone, zero-hallucination US equity research and quantitative screening suite for **Google Antigravity**, completely isolated from A-share/HKEX frameworks. Built on **`edgartools` (SEC EDGAR XBRL + footnotes)**, **`yfinance` + FRED** (market data & 10Y Treasury yields, `$0` cost), **empirically validated US frameworks** (Piotroski F-Score, Beneish M-Score, Sloan Accruals, `FCF − SBC`, ROIC vs. WACC, Reverse DCF), and **point-in-time backtesting** (`backtest_pit.py`).

## One-Sentence Trigger

Simply say: **"Analyze US stock AAPL"** (or any US ticker / company name, or `/us-stock-analysis`). Full Phase 0–5 SOP lives in `.agents/skills/us-stock-analysis/SKILL.md`.

- **Optional Split Workflow (quota-saving):**
  - Say **"Draft \<TICKER\>"** (or **"Draft US stock \<TICKER\>"**) in Gemini Tasks (Web) or any runner → automatically follow `DRAFT_SOP.md` (Phase 0–3 draft only, pushed to `draft/<TICKER>`).
  - Say **"Finalize \<TICKER\>"** (or `/finalize-report <TICKER>`) in Antigravity → follow `.agents/skills/finalize-report/SKILL.md` (Phase 4 independent audit + Phase 5 A4 PDF & Drive archive).

## Repository Structure

- `.agents/rules/us-iron-rules.md` — Six non-negotiable US forensic & deterministic math rules
- `.agents/skills/us-stock-analysis/` — Main skill SOP, deterministic Python scripts (`scripts/`), sector routing, report blueprint & v1.1 style standard (`references/us-style-standard.md`, ported from `f43d/agy-zhangstock`), and offline `theme.css` + `echarts.min.js` (`assets/`)
- `.agents/agents/` — 4 specialized subagents:
  - `us-extractor` (`flash`): SEC EDGAR XBRL & targeted footnote extraction (`fetch_edgar.py`) + deterministic verification (`verify_us_financials.py`)
  - `us-forensic` (`pro`): US GAAP forensic audit (GAAP vs. Non-GAAP bridge, SBC dilution, capital allocation, off-balance-sheet leases/debt, Form 4 insider activity, sector-specific KPIs)
  - `us-market` (`flash`): Market snapshot, peer multiples, 10Y Treasury risk-free rate (`fetch_us_market.py`), and post-filing catalysts
  - `us-auditor` (`flash`, strictly read-only): Independent audit paired with deterministic `check_us_numbers.py`
- `scripts/` → `.agents/skills/us-stock-analysis/scripts/` (relative symlink, single source of truth)
- `models.yaml` — Lead analyst & subagent model routing
- `companies/<TICKER>/` — Per-ticker `stance.md` thesis tracker (Git-tracked for cross-harness portability)
- `workspace/<TICKER>/` — Per-ticker isolated plain-text forensic cache (`raw_edgar.json`, `verified_metrics.json`, `forensic_findings.md`, `report_zh_v1.md`, `charts_zh_v1.json`) reused incrementally on subsequent quarterly earnings runs
- `output/` — Local staging for default Traditional Chinese 4-format deliverables (`PDF` & `HTML` gitignored and archived to Google Drive `US-Stocks/<TICKER>/<period>/` when `gdrive` is connected; NotebookLM `.md` kept in both Drive and `output/`):
  1. A4 機構級 PDF 報告 (`output/<TICKER>_<period>_us_zh_report.pdf` → Drive)
  2. 自包含 HTML 報告（內嵌 ECharts SVG）(`output/<TICKER>_<period>_us_zh_report.html` → Drive)
  3. NotebookLM 專用 Markdown (`output/<TICKER>_<公司>_<period>_<rating>_<score>分.md` → Drive + Git)
  4. 原始內容契約與圖表設定 (`workspace/<TICKER>/report_zh_v1.md` ｜ `workspace/<TICKER>/charts_zh_v1.json` → Git)
- `tests/` — Deterministic smoke test fixtures

## Common Commands

```bash
# 1. Smoke test the deterministic US GAAP verifier
python3 scripts/verify_us_financials.py --input tests/sample_us_extracted.json --output /tmp/us_verify_pass.json

# 2. Fetch SEC EDGAR XBRL + targeted footnotes (requires EDGAR_IDENTITY env var or --identity)
uv run --python 3.12 --with edgartools python3 scripts/fetch_edgar.py --ticker AAPL --identity "YourName your@email.com"

# 3. Fetch market data, peer multiples, and FRED 10Y Treasury yield ($0, no API keys)
uv run --python 3.12 --with yfinance python3 scripts/fetch_us_market.py --ticker AAPL --peers MSFT,GOOGL,AMZN,META

# 4. Run point-in-time (no look-ahead) quant factor backtest
uv run --python 3.12 --with edgartools --with yfinance --with pandas --with numpy python3 scripts/backtest_pit.py --tickers AAPL,MSFT,GOOGL,META,AMZN --start 2021-01-01 --end 2025-12-31 --identity "YourName your@email.com"

# 5. Deterministic number gate & default Traditional Chinese 4-format report build (PDF + HTML + NotebookLM MD)
python3 scripts/check_us_numbers.py --ticker AAPL
python3 scripts/build_us_report.py --ticker AAPL
# (Direct PDF builder alias: python3 scripts/build_us_pdf_report.py --ticker AAPL; legacy English HTML: --legacy-en)
```

## Guardrails

- Never perform mental math for ratios, scores, TTM rollups, WACC, or Reverse DCF — all numbers come from `scripts/verify_us_financials.py`.
- Never commit API keys or personal emails; configure `EDGAR_IDENTITY="Name email@domain.com"` via environment variable.
- Educational research only — not investment advice.

## Scaffold Provenance & Update Check

Instantiated from `f43d/antigravity-scaffold`; pinned in `SCAFFOLD-VERSION`.
Before changing `AGENTS.md`, `.agents/`, or `scripts/` — or whenever the user asks about scaffold updates — run `python3 scripts/sync_scaffold.py --check --root .` if it exists. Shared files are `.agents/agents/{planner,executor,reviewer}.md`, `.agents/skills/{bootstrap,call-it-a-day,new-project,resume,review-change}/`, `scripts/end-of-day.py`, `scripts/check_rules_sync.py`, `scripts/sync_scaffold.py`, and `CLAUDE.md`. Never overwrite `AGENTS.md` prose, `docs/`, `CHANGELOG.md`, `.github/`, or project code without explicit approval.

## Interaction & Check-In Rules

- **Proactive check-in**: Pause and state what you are about to do and why before any non-trivial change.
- **Multiple-choice format**: Always present all options alongside `(Recommended — <brief reason>)` on the recommended option (plus `Type your own answer`).

## Commits & PRs

- Conventional commits: `<type>(<scope>): <summary>`.
- Push to a feature branch and open a PR; run `/call-it-a-day` (`python3 scripts/end-of-day.py --markdown`) to snapshot session/decision/changelog updates before wrapping up.

## When to Stop and Ask

- Changing schema / deps / auth, contradicting a settled decision in `docs/DECISIONS.md`, or the same verification/audit check failing twice.
