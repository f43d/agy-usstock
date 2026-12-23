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
