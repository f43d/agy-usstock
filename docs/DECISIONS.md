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
