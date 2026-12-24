# Decision log

**Append-only.** Newest entry at the bottom. Each entry:

```
## YYYY-MM-DD — short title
- **Decision**:
- **Context**:
- **Alternatives rejected**:
- **Consequence**:
- **Cost to revisit**:
```

---

## 2026-12-22 — Default to Traditional Chinese 4-format output (`agy-zhangstock` v1.1 standard)

- **Decision**: Make Traditional Chinese (`繁體中文`) 4-format output (A4 PDF + self-contained ECharts SVG HTML + NotebookLM Markdown + `report_zh_v1.md` / `charts_zh_v1.json`) the default output mode of `agy-usstock`, backed by `assets/theme.css`, offline `assets/echarts.min.js`, and `scripts/build_us_pdf_report.py` (delegated from `scripts/build_us_report.py`).
- **Context**: `f43d/agy-zhangstock` established a proven v1.1 visual/pagination standard (Noto Sans CJK TC, semantic palette, 9 fixed components, ECharts SVG, `≤18%` avg bottom blank). Keeping a unified visual language across HK/A-share and US equity reports improves readability and cross-report comparability.
- **Alternatives rejected**: Maintaining separate bespoke CSS/HTML per report; keeping English-only simple HTML as the default output; using canvas charts or external CDN fonts.
- **Consequence**: `scripts/build_us_report.py --ticker <TICKER>` now produces all 4 formats by default (legacy English HTML preserved via `--legacy-en`); `output/*.pdf` is tracked in git; `check_us_numbers.py` defaults to `report_zh_v1.md` and matches Traditional Chinese units (`億美元`, `倍`, `天`, `US$`).
- **Cost to revisit**: Low — `--legacy-en` flag and `report_v1.md` remain supported without breaking changes.

## 2026-12-22 — Inherit `call-it-a-day` end-of-day routine from `f43d/antigravity-scaffold`

- **Decision**: Adopt `.agents/skills/call-it-a-day/SKILL.md`, `scripts/end-of-day.py`, `docs/sessions/`, `docs/DECISIONS.md`, `docs/HANDOFF.md`, and `CHANGELOG.md` from `f43d/antigravity-scaffold`.
- **Context**: Ensures every working session leaves a structured diff-backed session log, append-only decision record, and user-facing changelog before pushing to remote.
- **Alternatives rejected**: Ad-hoc git-commit-only wrap-ups without persistent session or decision logs.
- **Consequence**: Saying "call it a day" or invoking `/call-it-a-day` runs `scripts/end-of-day.py --markdown` and previews structured session/decision/changelog updates for approval before committing.
- **Cost to revisit**: Low — pure Markdown docs plus one stdlib-only Python script.

## 2026-12-22 — Hybrid storage architecture (GitHub plain-text cache + Google Drive deliverables archive)

- **Decision**: Adopt **Option 1 (Hybrid)**: keep lightweight, git-diffable plain-text memory (`companies/<TICKER>/stance.md`, `workspace/<TICKER>/*.json`, `workspace/<TICKER>/*.md`) in GitHub for incremental quarterly reruns and 100% AI-harness portability, while archiving heavy binary deliverables (`*.pdf`, `*.html`, plus NotebookLM `*.md`) in Google Drive under `US-Stocks/<TICKER>/<period>/` (`US-Stocks` folder ID `1mN4xr9SCTFdfhXlsl0IqIWb7xTckeoO7`). Re-add `output/*.pdf` and `output/*.html` to `.gitignore`.
- **Context**: Ongoing quarterly reruns (e.g., AAPL Q1/Q2 FY2027) benefit from reusing prior 10-K baselines and forensic digests without re-processing from scratch, while keeping `.git` free of multi-megabyte binary bloat and staying portable across any AI coding harness (Claude Code, Cursor, OpenCode, Codex, etc.).
- **Alternatives rejected**: Google Drive-First (creates OAuth/MCP lock-in when switching AI harnesses and loses `git diff` history); GitHub-Only with tracked PDFs/HTMLs (bloats `.git` history across dozens of stocks and quarters).
- **Consequence**: Any AI harness can `git clone` and immediately run incremental quarterly updates using `workspace/<TICKER>/` + `companies/<TICKER>/stance.md`; when `gdrive` is connected, Phase 5 uploads `PDF`/`HTML`/`NotebookLM MD` to `US-Stocks/<TICKER>/<period>/`; otherwise it degrades gracefully to local `output/`.
- **Cost to revisit**: Low — Drive folder ID is documented in `SKILL.md` and `.gitignore` is two lines.

## 2026-12-23 — Adopt "$0 Upgrade Pack" (Live `^TNX` Fallback, Deterministic Peer Percentiles, Blinded Pass & Adversarial Debate)

- **Decision**: Upgrade the `us-stock-analysis` pipeline with `edgartools >= 6.7.0` compatibility (including `LongTermNotesPayable` / `NotesPayableCurrent` XBRL mapping), a 4-tier live 10Y Treasury cascade (`FRED CSV` → `FRED_API_KEY` → Yahoo `^TNX / 10` → `4.25%`), deterministic peer `EV/EBIT` / `FCF Yield` medians & percentiles, Phase 2A Chicago Booth Blinded Numeric Pass (`blind_metrics.py`), and Phase 2.5 2-round Bull vs. Bear Debate + Risk Manager adjudication (`us-bull.md`, `us-bear.md`, `us-risk-manager.md`).
- **Context**: The `AAPL` baseline run hit `edgartools 6.7.0` API deprecations and a FRED timeout that fell back to `4.25%` vs. live `5.02%`. Adding blinded numeric anchoring and structured adversarial debate counters mega-cap brand/AI narrative bias without adding any paid API dependencies.
- **Alternatives rejected**: Subscribing to paid data APIs (FMP/Polygon/OpenBB Pro); keeping single-pass narrative synthesis without blinded numeric anchoring.
- **Consequence**: Proven on `ORCL` FY2026 (`58/100` blinded → `64/100` Hold after debate; live `5.01%` `^TNX`; `$122.34B` long-term notes accurately captured). Slight increase in Phase 2/2.5 workspace files (`blinded_*`, `bull_case.md`, `bear_case.md`, `risk_verdict.md`).
- **Cost to revisit**: Low — all additions are modular scripts and Markdown agent prompts.

## 2026-12-24 — Hybrid Storage Parity with `agy-zhangstock` (`scripts/sync_gdrive.py` + Tests + `ORCL` Backfill)

- **Decision**: Add a stdlib-only `scripts/sync_gdrive.py` helper (`--status`, `--push`, `--pull`, `--graceful` default / `--strict`), extend `.gitignore` to exclude intermediate `workspace/**/*.pdf` and `workspace/**/*.png`, add stdlib unit tests (`tests/test_sync_gdrive.py`), preserve the existing `US-Stocks/<TICKER>/<PERIOD>/` Drive layout (matching `AAPL/FY2026` with zero fragmentation), and backfill `ORCL/FY2026/` deliverables to Google Drive.
- **Context**: Brings `agy-usstock` to full operational parity with sibling repo `agy-zhangstock`'s Hybrid Storage Architecture while ensuring every ticker run can idempotently push/pull Drive archives and degrade gracefully when `gdrive` CLI is absent.
- **Alternatives rejected**: Switching `US-Stocks/<TICKER>/` to `reports/<PERIOD>/` (would fragment the existing `US-Stocks/AAPL/FY2026/` folder); adding third-party Python Google API SDK dependencies.
- **Consequence**: Full CLI parity, idempotent uploads (`mutate update` vs `mutate upload`), deterministic unit test coverage (`tests/test_sync_gdrive.py`), and both `AAPL/FY2026` and `ORCL/FY2026` archived in `US-Stocks`.
- **Cost to revisit**: Low — stdlib-only script and unit tests.
