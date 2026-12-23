#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_report.py — 張氏法證財務分析 統一報告渲染器（v1.0）

用途
    把「內容」與「樣式」徹底分離：分析員只寫 Markdown ＋ charts.json，
    本腳本套用 assets/theme.css 產出 HTML，再用 Chromium 列印 A4 PDF。
    這樣同一套框架產出的每一份報告，字階、色票、元件、分頁完全一致。

用法
    python3 build_report.py --md report.md --charts charts.json \
        --out output/00992_2026H1_zhang_report --pdf

Markdown 契約（見 references/style-standard.md）
    ---                        ← front matter（Hero 區）
    title / subtitle / rating / rating_level / score / score_note / valuation / chips
    ---
    # 省略（H1 由 title 產生）
    ## 第 2 章｜這家公司靠什麼賺錢？      → 章節眉標＋標題
    > [!TLDR] 本章一句話…                → 黃框
    > [!VERDICT] 建議：持有觀察 …         → 藍框（五級建議三要素）
    > [!NOTE] / [!WARN] / [!NEG]         → 灰／橙／紅框
    [[kpi]] + 3 欄表（指標｜數值｜說明）×6 → KPI 卡
    [[cards]] + 4 欄表（狀態｜指標｜數值｜說明） → 資訊卡
    [[fig:ID]]                           → 圖卡（標題/圖/圖說/來源取 charts.json）
    | 表 | …                              → 細線表
    ---（文末）---                        → 自動收成 <details> 技術附錄
"""
import argparse, html, json, re, shutil, subprocess, sys
from datetime import datetime
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
THEME = SKILL / "assets/theme.css"

PALETTE = ["#1A73E8", "#12B5CB", "#FA903E", "#1E8E3E", "#D93025", "#9AA0A6"]
FONT = "'Noto Sans CJK TC','Noto Sans TC',sans-serif"
ALLOWED_H = (200, 240, 300)          # 標準圖高，禁止任意高度


# ---------------------------------------------------------------- front matter
def split_front_matter(text):
    if not text.lstrip().startswith("---"):
        return {}, text
    parts = text.split("\n---", 1)
    head = parts[0].lstrip("-").strip()
    body = parts[1].lstrip("-").strip() if len(parts) > 1 else ""
    meta = {}
    for ln in head.splitlines():
        if ":" in ln:
            k, v = ln.split(":", 1)
            meta[k.strip()] = v.strip()
    return meta, body


# ---------------------------------------------------------------- inline markup
def _safe_link(m):
    label, href = m.group(1), m.group(2).strip()
    if not re.match(r"^(https?://|#|mailto:)", href, re.IGNORECASE):
        return label
    return f'<a href="{html.escape(href, quote=True)}">{label}</a>'


def inline(t):
    t = html.escape(t, quote=False)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    t = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", _safe_link, t)
    return t


def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def is_sep(row):
    return all(re.fullmatch(r":?-{2,}:?", c or "-") for c in row)


_NUM_UNIT_RE = re.compile(
    r"^[+＋−-]?\s*(?:US\$|HK\$|RMB|CNY|¥|\$)?\s*"
    r"[\d,]+(?:\.\d+)?\s*"
    r"(?:%|pp|[xX]|倍|億|萬|千|百萬|十億|天|元|港仙|美仙|股|億股|萬股)?"
    r"(?:（[^）]{1,6}）|\([^)]{1,6}\))?$"
)
_NEG_NUM_RE = re.compile(
    r"^[−-]\s*(?:US\$|HK\$|RMB|CNY|¥|\$)?\s*[\d,]"
)
_PLACEHOLDER_RE = re.compile(r"^(?:|[—–-]+|n/a|N/A)$")


def _strip_md(c: str) -> str:
    t = (c or "").strip()
    if len(t) >= 4 and t.startswith("**") and t.endswith("**"):
        t = t[2:-2].strip()
    if len(t) >= 2 and t.startswith("`") and t.endswith("`"):
        t = t[1:-1].strip()
    return t


def _is_numeric_cell(c: str) -> bool:
    return bool(_NUM_UNIT_RE.fullmatch(_strip_md(c)))


def _is_placeholder(c: str) -> bool:
    return bool(_PLACEHOLDER_RE.fullmatch(_strip_md(c)))


def _is_negative_cell(c: str) -> bool:
    return bool(_NEG_NUM_RE.match(_strip_md(c)))


def table_html(rows, cls="", head=True, aligns=None):
    out = [f'<table class="{cls}">' if cls else "<table>"]
    body = rows[1:] if (head and rows) else rows
    ncols = max((len(r) for r in rows), default=0)

    # 欄級對齊判定：整欄統一右對齊（含表頭 th.num、粗體數字、負數與佔位符），
    # 混合敘述文字欄則整欄統一左對齊，杜絕同欄左右跳動與表頭錯位。
    col_is_num = [False] * ncols
    for j in range(ncols):
        if aligns and j < len(aligns) and aligns[j] in ("left", "right"):
            col_is_num[j] = (aligns[j] == "right")
            continue
        if j == 0:
            col_is_num[j] = False
            continue
        non_ph = [r[j] for r in body if j < len(r) and not _is_placeholder(r[j])]
        if non_ph and all(_is_numeric_cell(c) for c in non_ph):
            col_is_num[j] = True

    if head and rows:
        ths = []
        for j, c in enumerate(rows[0]):
            k = ' class="num"' if (j < ncols and col_is_num[j]) else ""
            ths.append(f"<th{k}>{inline(c)}</th>")
        out.append("<thead><tr>" + "".join(ths) + "</tr></thead>")

    out.append("<tbody>")
    for r in body:
        tds = []
        for j, c in enumerate(r):
            classes = []
            if j < ncols and col_is_num[j]:
                classes.append("num")
            is_neg = _is_negative_cell(c) and _is_numeric_cell(c)
            if is_neg:
                classes.append("neg")
            # td.neg 已設 font-weight:700；移除外層重複 ** 以免 strong{color:var(--ink)} 蓋掉紅色語義
            cell_txt = _strip_md(c) if (is_neg and (c or "").strip().startswith("**") and (c or "").strip().endswith("**")) else c
            klass = " ".join(classes)
            tds.append(f'<td class="{klass}">{inline(cell_txt)}</td>' if klass else f"<td>{inline(cell_txt)}</td>")
        out.append("<tr>" + "".join(tds) + "</tr>")
    out.append("</tbody></table>")
    return "\n".join(out)


# ---------------------------------------------------------------- components

def drop_header(rows):
    """表格首列若是欄頭（KPI／狀態／指標／數值），略過"""
    if rows:
        first = " ".join(rows[0])
        if re.search(r"^(KPI|狀態|指標|項目)|數值|一句話解讀|說明$", first):
            return rows[1:]
    return rows

def kpi_html(rows):
    """狀態欄可留空；數值顏色由狀態決定"""
    rows = drop_header(rows)
    blocks = []
    for r in rows[:6]:
        state = (r[0] if len(r) > 3 else "").strip().lower()
        if len(r) > 3:
            label, val, note = r[1], r[2], r[3]
        else:
            label, val, note = r[0], r[1], r[2]
        cls = {"紅": "neg", "橙": "warn", "綠": "pos", "red": "neg", "amber": "warn", "green": "pos"}.get(state, "")
        blocks.append(
            f'<div class="kpi {cls}"><div class="l">{inline(label)}</div>'
            f'<div class="v">{inline(val)}</div><div class="n">{inline(note)}</div></div>')
    return '<div class="kpi-grid">' + "".join(blocks) + "</div>"


def cards_html(rows):
    rows = drop_header(rows)
    blocks = []
    for r in rows:
        state = (r[0] or "").strip().lower()
        label, val, note = r[1], r[2], r[3] if len(r) > 3 else ""
        cls = {"紅": "neg", "橙": "warn", "黃": "warn", "綠": "pos",
               "red": "neg", "amber": "warn", "green": "pos", "info": "info"}.get(state, "")
        blocks.append(
            f'<div class="card {cls}"><div class="k">{inline(label)}</div>'
            f'<div class="v">{inline(val)}</div><div class="n">{inline(note)}</div></div>')
    return '<div class="cards">' + "".join(blocks) + "</div>"


def terms_html(rows):
    rows = drop_header(rows)
    out = ['<div class="terms">']
    for r in rows:
        out.append(f'<div class="row"><dt>{inline(r[0])}</dt><dd>{inline(r[1])}</dd></div>')
    out.append("</div>")
    return "\n".join(out)


def fig_html(fid, charts):
    if fid not in charts:
        raise SystemExit(f"[ERROR] 正文引用 [[fig:{fid}]]，但 charts JSON 找不到對應定義")
    c = charts[fid] or {}
    h = c.get("height", 240)
    if h not in ALLOWED_H:
        raise SystemExit(f"[ERROR] 圖 {fid} 高度 {h} 不在標準值 {ALLOWED_H} 內")
    src = f'<div class="source">{inline(c.get("source",""))}</div>' if c.get("source") else ""
    return (f'<figure class="fig" id="{html.escape(fid, quote=True)}">' +
            f'<div class="figtitle">{inline(c.get("title", fid))}</div>' +
            f'<div class="chart" id="{html.escape(fid, quote=True)}_c" style="height:{h}px"></div>' +
            f'<div class="whathis"><b>這張圖告訴你什麼：</b>{inline(c.get("tell",""))}</div>' +
            src + "</figure>")


def hero_html(meta):
    level = meta.get("rating_level", "hold")
    chips = [c.strip() for c in meta.get("chips", "").split("|") if c.strip()]
    chip_html = "".join(
        f'<span class="chip {"g" if ("通過" in c or "PASS" in c) else ("o" if "非投資建議" in c else "")}">{inline(c)}</span>'
        for c in chips)
    score_cls = meta.get("score_class", "")
    val = meta.get("valuation", "")
    return f"""<header class="hero">
  <h1>{inline(meta.get("title",""))}</h1>
  <div class="meta">{inline(meta.get("subtitle",""))}</div>
  {f'<div style="margin-top:2.5mm">{chip_html}</div>' if chips else ''}
  <div class="conclusion">{inline(meta.get("conclusion",""))}</div>
  <div class="verdict-line">
    <span class="rating lv-{level}">{inline(meta.get("rating",""))}</span>
    <span class="score {score_cls}">財務質地 {inline(meta.get("score",""))} / 100</span>
    {f'<span class="chip o">{inline(val)}</span>' if val else ''}
  </div>
  {f'<p class="note" style="margin-top:2mm">{inline(meta.get("score_note",""))}</p>' if meta.get("score_note") else ''}
</header>"""


# ---------------------------------------------------------------- markdown → html
def convert(md, charts):
    out, lines, i = [], md.split("\n"), 0
    in_code = False

    while i < len(lines):
        ln, s = lines[i], lines[i].strip()

        if s.startswith("```"):
            out.append("</pre>" if in_code else '<pre class="code">')
            in_code = not in_code
            i += 1
            continue
        if in_code:
            out.append(html.escape(ln)); i += 1; continue
        if not s:
            i += 1; continue

        # blockquote callouts
        if s.startswith(">"):
            buf = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                buf.append(lines[i].strip().lstrip(">").strip()); i += 1
            txt = " ".join(x for x in buf if x)
            m = re.match(r"\[!(\w+)\]\s*(.*)$", txt)
            kind, body = (m.group(1).upper(), m.group(2)) if m else ("NOTE", txt)
            klass = {"TLDR": "tldr", "VERDICT": "verdict-box", "NOTE": "callout",
                     "WARN": "callout warn", "NEG": "callout neg", "POS": "callout pos"}.get(kind, "callout")
            out.append(f'<div class="{klass}"><p>{inline(body)}</p></div>')
            continue

        # tables / special grids
        if s.startswith("|"):
            rows = []
            aligns = None
            while i < len(lines) and lines[i].strip().startswith("|"):
                r_cells = cells(lines[i])
                if is_sep(r_cells) and aligns is None:
                    aligns = [
                        "right" if (c.endswith(":") and not c.startswith(":"))
                        else ("left" if (c.startswith(":") and not c.endswith(":")) else None)
                        for c in r_cells
                    ]
                else:
                    rows.append(r_cells)
                i += 1
            prev = out[-1] if out else ""
            marker = prev.replace("<!--", "").replace("-->", "").strip() if prev.startswith("<!--") else ""
            if marker == "kpi":
                out.pop(); out.append(kpi_html(rows))
            elif marker == "cards":
                out.pop(); out.append(cards_html(rows))
            elif marker == "terms":
                out.pop(); out.append(terms_html(rows))
            else:
                out.append(table_html(rows, aligns=aligns))
            continue

        # explicit grid markers
        if s in ("[[kpi]]", "[[cards]]", "[[terms]]"):
            out.append(f"<!--{s[2:-2]}-->")
            i += 1; continue

        # figures
        m = re.match(r"\[\[fig:([\w\-]+)\]\]", s)
        if m:
            out.append(fig_html(m.group(1), charts)); i += 1; continue

        if s == "[[appendix]]":
            out.append("<!--APPENDIX-->"); i += 1; continue

        if s.startswith("---"):
            # 只有緊鄰「## 附錄 / ## 技術附錄」的分隔線才開啟折疊附錄；章節間 --- 轉為 <hr/>
            nxt = ""
            j = i + 1
            while j < len(lines) and not lines[j].strip():
                j += 1
            if j < len(lines):
                nxt = lines[j].strip()
            if re.match(r"^#{1,3}\s*(技術)?附錄", nxt):
                out.append("<!--APPENDIX-->")
            else:
                out.append("<hr/>")
            i += 1; continue

        m = re.match(r"^(#{1,4})\s+(.*)$", s)
        if m:
            lvl, txt = len(m.group(1)), m.group(2)
            if lvl == 2:
                mm = re.match(r"^第\s*(\d+)\s*章\s*[｜|]?\s*(.*)$", txt)
                if mm:
                    out.append(f'<h2><span class="no">第 {mm.group(1)} 章</span>{inline(mm.group(2))}</h2>')
                else:
                    out.append(f"<h2>{inline(txt)}</h2>")
            else:
                out.append(f"<h{lvl}>{inline(txt)}</h{lvl}>")
            i += 1; continue

        if re.match(r"^\s*[-*]\s+", ln):
            items = []
            while i < len(lines) and re.match(r"^\s*[-*]\s+", lines[i]):
                items.append(re.sub(r"^\s*[-*]\s+", "", lines[i])); i += 1
            out.append("<ul>" + "".join(f"<li>{inline(x)}</li>" for x in items) + "</ul>")
            continue
        if re.match(r"^\s*\d+\.\s+", ln):
            items = []
            while i < len(lines) and re.match(r"^\s*\d+\.\s+", lines[i]):
                items.append(re.sub(r"^\s*\d+\.\s+", "", lines[i])); i += 1
            out.append("<ol>" + "".join(f"<li>{inline(x)}</li>" for x in items) + "</ol>")
            continue

        out.append(f"<p>{inline(s)}</p>"); i += 1

    if in_code:
        out.append("</pre>")
    return "\n".join(out)


# ---------------------------------------------------------------- charts payload
def chart_js(charts):
    """套用統一圖表主題：字體、色序、關動畫、禁用項檢查（含單 grid 雙 Y 軸與柱線混搭阻斷）"""
    payload = {}
    for fid, c in charts.items():
        opt = dict(c.get("option", {}))
        opt.setdefault("animation", False)
        opt.setdefault("textStyle", {"fontFamily": FONT})
        opt.setdefault("color", PALETTE)
        blob = json.dumps(opt, ensure_ascii=False)
        for banned in ("radar", "graph", "sankey"):
            if f'"{banned}"' in blob:
                raise SystemExit(f"[ERROR] 圖 {fid} 使用禁用圖表類型：{banned}")
        # 檢查每個 grid 是否超過 1 條 Y 軸
        y_raw = opt.get("yAxis")
        if isinstance(y_raw, list):
            grid_y_counts = {}
            for ya in y_raw:
                if isinstance(ya, dict):
                    gi = int(ya.get("gridIndex", 0))
                    grid_y_counts[gi] = grid_y_counts.get(gi, 0) + 1
                    if grid_y_counts[gi] > 1:
                        raise SystemExit(f"[ERROR] 圖 {fid} grid {gi} 違反單一 Y 軸規範（禁止雙 Y 軸）")
        # 檢查同一 grid（依 xAxisIndex/yAxisIndex 對應之 gridIndex）是否柱線混搭
        x_raw = opt.get("xAxis")
        x_axes = x_raw if isinstance(x_raw, list) else ([x_raw] if isinstance(x_raw, dict) else [])
        grid_types = {}
        for s in (opt.get("series") or []):
            if not isinstance(s, dict):
                continue
            stype = s.get("type")
            if stype not in ("bar", "line"):
                continue
            xi = int(s.get("xAxisIndex", 0))
            gi = int(x_axes[xi].get("gridIndex", 0)) if xi < len(x_axes) and isinstance(x_axes[xi], dict) else 0
            grid_types.setdefault(gi, set()).add(stype)
            if {"bar", "line"}.issubset(grid_types[gi]):
                raise SystemExit(f"[ERROR] 圖 {fid} grid {gi} 違反規範（禁止柱線同圖混搭）")
        payload[fid + "_c"] = opt
    return json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")


# ---------------------------------------------------------------- assemble
HTML_SHELL = """<!DOCTYPE html>
<html lang="zh-Hant"><head><meta charset="utf-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>{title}</title>
<style>
{css}
</style></head>
<body><div class="page">
{hero}
{body}
</div>
<script>{echarts}</script>
<script>
var OPTS = {opts};
Object.keys(OPTS).forEach(function(id){{
  var el = document.getElementById(id);
  if(!el || typeof echarts === 'undefined') return;
  var c = echarts.init(el, null, {{renderer:'svg'}});
  c.setOption(OPTS[id]);
  window.addEventListener('resize', function(){{ c.resize(); }});
}});
window.__chartsDone = true;
</script>
</body></html>"""


def chart_to_markdown(fid, charts):
    """將 charts_v1.json 的單張圖（含雙子圖）展開為 NotebookLM 可精準檢索的 Markdown 表格與圖說。"""
    c = charts.get(fid) or {}
    title = c.get("title", fid)
    tell = c.get("tell", "")
    source = c.get("source", "")
    opt = c.get("option") or {}

    out = [f"### {title}", ""]
    x_raw = opt.get("xAxis")
    y_raw = opt.get("yAxis")
    x_axes = x_raw if isinstance(x_raw, list) else ([x_raw] if isinstance(x_raw, dict) else [])
    y_axes = y_raw if isinstance(y_raw, list) else ([y_raw] if isinstance(y_raw, dict) else [])
    series_list = opt.get("series") or []

    # 按 (xAxisIndex, yAxisIndex) 分組（支援單圖、雙子圖與橫向條形圖 yAxis.data）
    grouped = {}
    for s in series_list:
        if not isinstance(s, dict):
            continue
        xi = int(s.get("xAxisIndex", 0))
        yi = int(s.get("yAxisIndex", 0))
        grouped.setdefault((xi, yi), []).append(s)

    for (xi, yi) in sorted(grouped.keys()):
        cat_data = []
        if xi < len(x_axes) and isinstance(x_axes[xi], dict):
            cat_data = x_axes[xi].get("data") or []
        if not cat_data and yi < len(y_axes) and isinstance(y_axes[yi], dict):
            cat_data = y_axes[yi].get("data") or []
        ser_group = grouped[(xi, yi)]
        if cat_data and ser_group:
            headers = ["期間／項目"] + [s.get("name") or f"序列{k+1}" for k, s in enumerate(ser_group)]
            out.append("| " + " | ".join(str(h) for h in headers) + " |")
            out.append("|" + "|".join("---" for _ in headers) + "|")
            for row_i, cat_lbl in enumerate(cat_data):
                vals = [str(cat_lbl)]
                for s in ser_group:
                    data = s.get("data") or []
                    cell = data[row_i] if row_i < len(data) else "—"
                    if isinstance(cell, dict):
                        cell = cell.get("value", "—")
                    vals.append("—" if cell is None else str(cell))
                out.append("| " + " | ".join(vals) + " |")
            out.append("")

    if tell:
        out.append(f"> **這張圖告訴你什麼**：{tell}")
        out.append("")
    if source:
        out.append(f"（{source}）")
        out.append("")
    return "\n".join(out).rstrip()


def export_notebook_md(meta, body_md, charts):
    """生成給 Google NotebookLM 專用之純淨 UTF-8 Markdown（展開圖表數據表、移除私有渲染標籤）。"""
    title = meta.get("title", "張氏法證財務分析")
    code = meta.get("code", "")
    period = meta.get("period", "")
    rating = meta.get("rating", "")
    score = meta.get("score", "")
    subtitle = meta.get("subtitle", "")
    valuation = meta.get("valuation", "")
    score_note = meta.get("score_note", "")

    head_lines = [
        f"# {title}",
        "",
        "## 報告元資料",
        "",
        f"- **股票代碼**：{code}" if code else "",
        f"- **報告期間**：{period}" if period else "",
        f"- **分析基準**：{subtitle}" if subtitle else "",
        f"- **五級建議**：{rating}" if rating else "",
        f"- **財務質地評分**：{score} / 100" if score else "",
        f"- **估值判斷**：{valuation}" if valuation else "",
        f"- **評分摘要**：{score_note}" if score_note else "",
        "",
        "---",
        "",
    ]
    # Compact consecutive blanks in header
    clean_head = []
    for ln in head_lines:
        if ln == "" and (not clean_head or clean_head[-1] == ""):
            continue
        clean_head.append(ln)

    body_out = []
    callout_labels = {
        "TLDR": "本章一句話",
        "VERDICT": "綜合建議",
        "NOTE": "備註",
        "WARN": "風險提示",
        "NEG": "警示",
        "POS": "正面亮點",
    }
    for ln in body_md.splitlines():
        s = ln.strip()
        if s in ("[[kpi]]", "[[cards]]", "[[terms]]"):
            continue
        m_fig = re.fullmatch(r"\[\[fig:([\w\-]+)\]\]", s)
        if m_fig:
            body_out.append(chart_to_markdown(m_fig.group(1), charts))
            continue
        m_co = re.match(r"^>\s*\[!(\w+)\]\s*(.*)$", s)
        if m_co:
            kind = m_co.group(1).upper()
            rest = m_co.group(2).strip()
            lbl = callout_labels.get(kind, kind)
            if rest.startswith(lbl):
                body_out.append(f"> {rest}")
            else:
                body_out.append(f"> **{lbl}**：{rest}")
            continue
        body_out.append(ln)

    return "\n".join(clean_head).rstrip() + "\n\n" + "\n".join(body_out).strip() + "\n"


def notebook_filename(meta, fallback_stem):
    """產生易於 NotebookLM 來源清單辨識的檔名：<code>_<公司>_<period>_<rating>_<score>分.md"""
    code = meta.get("code", "").strip()
    period = meta.get("period", "").strip()
    rating = meta.get("rating", "").strip()
    score = meta.get("score", "").strip()
    title = meta.get("title", "").strip()
    company = meta.get("company", "").strip()
    if not company and title:
        company = re.split(r"[（(\s]", title, maxsplit=1)[0].strip()
    parts = [p for p in (code, company, period, rating, f"{score}分" if score else "") if p]
    raw_name = "_".join(parts) if parts else f"{fallback_stem}_notebook"
    safe = re.sub(r'[\\/:*?"<>|]+', "", raw_name)
    return f"{safe}.md"


def resolve_chromium() -> Path:
    """跨平台解析 Chromium 路徑：$CHROME_BIN → Playwright 快取 → macOS Chrome → Linux 原路徑。"""
    import os
    env_bin = os.environ.get("CHROME_BIN", "").strip()
    if env_bin:
        p = Path(env_bin).expanduser()
        if p.is_file():
            return p

    for root in (
        Path.home() / "Library/Caches/ms-playwright",
        Path.home() / ".cache/ms-playwright",
    ):
        if not root.is_dir():
            continue
        for pat in (
            "chromium_headless_shell-*/chrome-headless-shell-*/chrome-headless-shell",
            "chromium-*/chrome-mac*/Chromium.app/Contents/MacOS/Chromium",
            "chromium-*/chrome-linux*/chrome",
        ):
            for h in sorted(root.glob(pat), reverse=True):
                if h.is_file():
                    return h

    for mac_p in (
        Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"),
        Path("/Applications/Chromium.app/Contents/MacOS/Chromium"),
    ):
        if mac_p.is_file():
            return mac_p

    for lin_p in (
        Path.home() / ".cache/ms-playwright/chromium_headless_shell-1259/chrome-headless-shell-linux64/chrome-headless-shell",
        Path.home() / ".cache/ms-playwright/chromium-1259/chrome-linux64/chrome",
    ):
        if lin_p.is_file():
            return lin_p

    for name in ("google-chrome", "chromium", "chromium-browser"):
        found = shutil.which(name)
        if found:
            return Path(found)

    raise SystemExit("[ERROR] 找不到 Chromium；請設 CHROME_BIN 或安裝 Google Chrome / playwright chromium")


def main():
    ap = argparse.ArgumentParser(
        description="美股繁體中文 PDF/HTML 統一報告渲染器：支援 --ticker/--code <TICKER>（自動讀 workspace/<TICKER>/）")
    ap.add_argument("--ticker", "--code", dest="code", default=None, help="美股代碼（自動讀 workspace/<TICKER>/report_zh_v1.md 與 charts_zh_v1.json）")
    ap.add_argument("--md", default=None, help="預設 workspace/[<TICKER>/]report_zh_v1.md（其次 report_v1.md）")
    ap.add_argument("--charts", default=None, help="預設 workspace/[<TICKER>/]charts_zh_v1.json（其次 charts_v1.json，可無）")
    ap.add_argument("--out", default=None, help="不含副檔名；預設 output/<TICKER>_<period>_us_zh_report")
    ap.add_argument("--no-pdf", dest="pdf", action="store_false", help="只出 HTML")
    ap.add_argument("--no-notebook", dest="notebook", action="store_false", help="不產出 NotebookLM 專用 Markdown")
    ap.add_argument("--echarts", default=None, help="echarts.min.js 路徑（預設自動尋找）")
    ap.set_defaults(pdf=True, notebook=True)
    a = ap.parse_args()

    ws_base = Path("workspace") / a.code if a.code else Path("workspace")

    # ---- 自動偵測輸入 ----
    if not a.md:
        for cand in (ws_base / "report_zh_v1.md", ws_base / "report_v1.md", ws_base / "report_draft.md"):
            if cand.is_file():
                a.md = str(cand); break
        if not a.md:
            raise SystemExit(f"[ERROR] 找不到內容契約：請先寫 {ws_base / 'report_zh_v1.md'}")
    if not a.charts:
        for cand in (ws_base / "charts_zh_v1.json", ws_base / "charts_v1.json"):
            if cand.is_file():
                a.charts = str(cand); break

    meta, body_md = split_front_matter(Path(a.md).read_text(encoding="utf-8"))
    charts = json.loads(Path(a.charts).read_text(encoding="utf-8")) if a.charts else {}
    created_date = (meta.get("created_at") or meta.get("date") or datetime.now().strftime("%Y-%m-%d")).strip()
    report_title = meta.get("title", "美股基本面與法證分析報告").strip()
    footer_left = f"{report_title} · 報告生成日期：{created_date}"
    footer_left_css = footer_left.replace("\\", "\\\\").replace('"', '\\"')
    css = THEME.read_text(encoding="utf-8").replace("__REPORT_FOOTER__", footer_left_css)
    body = convert(body_md, charts)

    if "<!--APPENDIX-->" in body:
        main_part, app = body.split("<!--APPENDIX-->", 1)
        app = app.replace("<!--APPENDIX-->", "<hr/>")
        body = (main_part + '<details class="appendix" open>'
                '<summary>技術附錄：會計恆等式日誌、原始申報索引、名詞表與審計聲明</summary>'
                + app + "</details>")

    echarts = ""
    if charts:
        cand = Path(a.echarts) if a.echarts else None
        if not cand or not cand.is_file():
            for p in (SKILL / "assets/echarts.min.js",
                      Path.cwd() / "output/echarts.min.js",
                      Path.home() / ".cache/zhang/echarts.min.js"):
                if p.is_file():
                    cand = p; break
        if not cand or not cand.is_file():
            raise SystemExit("[ERROR] 找不到 echarts.min.js（--echarts 指定）")
        echarts = cand.read_text(encoding="utf-8")

    doc = HTML_SHELL.format(
        title=html.escape(meta.get("title", "美股基本面與法證分析報告")),
        css=css, hero=hero_html(meta), body=body,
        echarts=echarts, opts=chart_js(charts))

    if not a.out:
        code = meta.get("code", "") or meta.get("ticker", "") or (a.code or "")
        period = meta.get("period", "")
        stem = "_".join(x for x in (code, period, "us_zh_report") if x) or "report"
        a.out = str(Path("output") / stem)

    out_html = Path(str(a.out) + ".html")
    out_html.parent.mkdir(parents=True, exist_ok=True)
    out_html.write_text(doc, encoding="utf-8")
    print(f"[OK] HTML {out_html}  ({len(doc)/1024:.0f} KB)")

    if a.notebook:
        nb_text = export_notebook_md(meta, body_md, charts)
        nb_path = out_html.parent / notebook_filename(meta, out_html.stem)
        nb_path.write_text(nb_text, encoding="utf-8")
        print(f"[OK] NBMD {nb_path}  ({len(nb_text)/1024:.0f} KB)")

    if a.pdf:
        binp = resolve_chromium()
        env = dict(**__import__("os").environ)
        if sys.platform.startswith("linux"):
            libs = Path.home() / ".chromium-libs/usr/lib/x86_64-linux-gnu"
            if libs.is_dir():
                env["LD_LIBRARY_PATH"] = str(libs) + ":" + env.get("LD_LIBRARY_PATH", "")
        pdf = str(a.out) + ".pdf"
        cmd = [str(binp)]
        if "headless-shell" not in binp.name:
            cmd.append("--headless")
        cmd.extend(["--no-sandbox", "--disable-gpu", "--hide-scrollbars",
                    "--no-pdf-header-footer", f"--print-to-pdf={pdf}",
                    "--virtual-time-budget=25000", out_html.resolve().as_uri()])
        cp = subprocess.run(cmd, env=env, capture_output=True, text=True)
        if cp.returncode != 0:
            err = (cp.stderr or cp.stdout or "").strip()[-800:]
            raise SystemExit(f"[ERROR] Chromium 列印 PDF 失敗（exit {cp.returncode}）：\n{err}")
        print(f"[OK] PDF  {pdf}  ({Path(pdf).stat().st_size/1024/1024:.2f} MB)")


if __name__ == "__main__":
    main()