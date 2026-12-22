#!/usr/bin/env python3
"""
Self-Contained Institutional HTML & Clean Markdown Report Builder for US Equities
Zero external CDN dependencies. Reads workspace/<TICKER>/report_v1.md and outputs:
  - output/<TICKER>_<period>_us_report.html
  - output/<TICKER>_<period>_us_report.md

Usage:
  python3 scripts/build_us_report.py --ticker AAPL
"""

import argparse
import html
import re
import sys
from pathlib import Path
from typing import Dict, List, Tuple

CSS = """
:root {
  --ink: #111827; --muted: #4b5563; --line: #e5e7eb;
  --bg: #ffffff; --surface: #f8fafc; --accent: #0f4c81;
  --ok: #047857; --warn: #b45309; --bad: #b91c1c;
}
* { box-sizing: border-box; }
body {
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
  color: var(--ink); background: var(--bg); line-height: 1.62;
  max-width: 960px; margin: 0 auto; padding: 36px 28px 64px;
}
header.hero {
  border-bottom: 2px solid var(--accent); padding-bottom: 16px; margin-bottom: 28px;
}
.hero-meta { display: flex; flex-wrap: wrap; gap: 10px; margin-top: 10px; }
.chip {
  display: inline-block; padding: 3px 10px; border-radius: 4px;
  font-size: 0.85rem; font-weight: 600; background: var(--surface); border: 1px solid var(--line);
}
.chip.rating { background: var(--accent); color: #fff; border-color: var(--accent); }
h1 { font-size: 1.85rem; margin: 0 0 6px; color: var(--ink); }
h2 { font-size: 1.3rem; margin: 30px 0 12px; padding-bottom: 6px; border-bottom: 1px solid var(--line); color: var(--accent); }
h3 { font-size: 1.05rem; margin: 20px 0 8px; }
p { margin: 10px 0; }
ul, ol { padding-left: 22px; margin: 10px 0; }
li { margin: 4px 0; }
blockquote {
  margin: 14px 0; padding: 12px 16px; background: var(--surface);
  border-left: 4px solid var(--accent); color: var(--muted);
}
table { width: 100%; border-collapse: collapse; margin: 16px 0; font-size: 0.92rem; }
th, td { border: 1px solid var(--line); padding: 8px 10px; text-align: left; }
th { background: var(--surface); font-weight: 600; }
tr:nth-child(even) td { background: #fcfcfd; }
code { background: #f3f4f6; padding: 1px 5px; border-radius: 3px; font-size: 0.88em; }
footer { margin-top: 40px; padding-top: 14px; border-top: 1px solid var(--line); font-size: 0.82rem; color: var(--muted); }
@media print { body { padding: 12px; max-width: none; } }
"""


def parse_frontmatter(text: str) -> Tuple[Dict[str, str], str]:
    meta: Dict[str, str] = {}
    if not text.startswith("---"):
        return meta, text
    parts = text.split("---", 2)
    if len(parts) < 3:
        return meta, text
    for line in parts[1].splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip().strip('"').strip("'")
    return meta, parts[2].lstrip("\n")


def _inline(text: str) -> str:
    s = html.escape(text)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", s)
    return s


def md_to_html(md_body: str) -> str:
    lines = md_body.splitlines()
    out: List[str] = []
    i = 0
    while i < len(lines):
        line = lines[i].rstrip()
        if not line.strip():
            i += 1
            continue
        if line.startswith("### "):
            out.append(f"<h3>{_inline(line[4:])}</h3>")
            i += 1
        elif line.startswith("## "):
            out.append(f"<h2>{_inline(line[3:])}</h2>")
            i += 1
        elif line.startswith("# "):
            out.append(f"<h1>{_inline(line[2:])}</h1>")
            i += 1
        elif line.startswith("> "):
            bq: List[str] = []
            while i < len(lines) and lines[i].startswith("> "):
                bq.append(_inline(lines[i][2:]))
                i += 1
            out.append(f"<blockquote>{'<br>'.join(bq)}</blockquote>")
        elif "|" in line and i + 1 < len(lines) and re.match(r"^\s*\|?[\s:-]+\|", lines[i + 1]):
            headers = [c.strip() for c in line.strip().strip("|").split("|")]
            i += 2
            rows: List[List[str]] = []
            while i < len(lines) and "|" in lines[i] and lines[i].strip():
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            thead = "".join(f"<th>{_inline(h)}</th>" for h in headers)
            tbody = "".join("<tr>" + "".join(f"<td>{_inline(c)}</td>" for c in r) + "</tr>" for r in rows)
            out.append(f"<table><thead><tr>{thead}</tr></thead><tbody>{tbody}</tbody></table>")
        elif re.match(r"^\s*[-*]\s+", line):
            items: List[str] = []
            while i < len(lines) and re.match(r"^\s*[-*]\s+", lines[i]):
                items.append(f"<li>{_inline(re.sub(r'^\s*[-*]\s+', '', lines[i]))}</li>")
                i += 1
            out.append(f"<ul>{''.join(items)}</ul>")
        else:
            out.append(f"<p>{_inline(line)}</p>")
            i += 1
    return "\n".join(out)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Build US equity report (default: Traditional Chinese v1.1 4-format PDF + HTML + NotebookLM MD)"
    )
    parser.add_argument("--ticker", required=True, help="Ticker symbol (e.g., AAPL)")
    parser.add_argument("--workspace", default=None, help="Workspace directory (default: workspace/<TICKER>)")
    parser.add_argument("--out-dir", default="output", help="Output directory")
    parser.add_argument("--legacy-en", action="store_true", help="Render legacy English HTML/Markdown from report_v1.md")
    parser.add_argument("--no-pdf", action="store_true", help="Skip PDF generation in default v1.1 mode")
    args = parser.parse_args()

    ticker = args.ticker.upper().strip()
    ws = Path(args.workspace) if args.workspace else Path("workspace") / ticker

    if not args.legacy_en:
        import subprocess
        pdf_script = Path(__file__).resolve().parent / "build_us_pdf_report.py"
        if not pdf_script.is_file():
            print(f"ERROR: Default v1.1 renderer not found at {pdf_script}", file=sys.stderr)
            return 1
        cmd = [sys.executable, str(pdf_script), "--ticker", ticker]
        if (ws / "report_zh_v1.md").is_file():
            cmd.extend(["--md", str(ws / "report_zh_v1.md")])
        if (ws / "charts_zh_v1.json").is_file():
            cmd.extend(["--charts", str(ws / "charts_zh_v1.json")])
        if args.no_pdf:
            cmd.append("--no-pdf")
        return subprocess.run(cmd).returncode

    report_path = ws / "report_v1.md"
    if not report_path.exists():
        print(f"ERROR: Draft report not found at {report_path}", file=sys.stderr)
        return 1

    raw = report_path.read_text(encoding="utf-8")
    meta, body = parse_frontmatter(raw)
    period_slug = re.sub(r"[^A-Za-z0-9_-]+", "_", meta.get("period", "latest")).strip("_")
    company = meta.get("company", ticker)
    rating = meta.get("rating", "N/A")
    price = meta.get("price", "N/A")
    score = meta.get("quality_score", "N/A")
    filing_date = meta.get("filing_date", "N/A")

    body_html = md_to_html(body)
    full_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(ticker)} — {html.escape(company)} US Equity Research</title>
  <style>{CSS}</style>
</head>
<body>
  <header class="hero">
    <h1>{html.escape(company)} ({html.escape(ticker)})</h1>
    <div class="hero-meta">
      <span class="chip rating">Rating: {html.escape(rating)}</span>
      <span class="chip">Price: ${html.escape(price)}</span>
      <span class="chip">Quality Score: {html.escape(score)}/100</span>
      <span class="chip">Period: {html.escape(meta.get('period', 'Latest'))}</span>
      <span class="chip">Filing Date: {html.escape(filing_date)}</span>
    </div>
  </header>
  <main>
    {body_html}
  </main>
  <footer>
    Generated by agy-usstock (SEC EDGAR XBRL + deterministic Python verification). Educational research only — not investment advice.
  </footer>
</body>
</html>
"""

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    html_path = out_dir / f"{ticker}_{period_slug}_us_report.html"
    md_path = out_dir / f"{ticker}_{period_slug}_us_report.md"
    html_path.write_text(full_html, encoding="utf-8")
    md_path.write_text(body, encoding="utf-8")

    print(f"OK: Built report deliverables:")
    print(f"  - {html_path}")
    print(f"  - {md_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
