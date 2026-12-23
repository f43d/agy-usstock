# Independent Read-Only Audit Report: Oracle Corporation (ORCL)

- **Audit Date**: `2026-12-23`
- **Target Draft**: `workspace/ORCL/report_zh_v1.md` + `workspace/ORCL/charts_zh_v1.json`
- **Grounding Sources Checked**: `workspace/ORCL/verified_metrics.json`, `workspace/ORCL/market_context.json`, `workspace/ORCL/number_check.md`, `workspace/ORCL/blinded_verdict.md`, `workspace/ORCL/risk_verdict.md`, `workspace/ORCL/forensic_findings.md`, `workspace/ORCL/market_context.md`.

## 1. Accounting Identity & Deterministic Verification
- **Accounting Identity Gate (`verify_us_financials.py`)**: `PASS` across all 4 annual periods (`FY2023–FY2026`, `diff_usd = 0.0`).
- **XBRL Completeness Check**: Verified `fetch_edgar.py` captured Oracle's `LongTermNotesPayable` (`$122.342B`), `DebtCurrent` (`$7.199B`), and `OperatingLeaseLiability` (`$30.190B`), totaling `$159.731B` (`1,597.3 億美元`), plus off-operating-lease `FinanceLeaseLiability` (`$7.701B`) explicitly disclosed in Ch. 4 & Ch. 5.
- **Deterministic Number Audit (`check_us_numbers.py`)**:
  - Total extracted figures: `174`
  - Directly matched to `verified_metrics.json`: `107` (`61.5%`)
  - Remaining `67` unmatched figures audited line-by-line: **100% trace to verified secondary/footnote sources** — specifically SEC XBRL footnotes (`$41.867B` undiscounted operating leases, `$11.460B` finance leases, `$90.250B` post-Yr5 debt maturities, `$10.126B` unrecognized tax benefits, `$46.093B` FY26 debt issuance), Q2 FY2027 10-Q/earnings release figures (`$22.089B` rev, `$14.328B` cloud, `$10.037B` OCI, `$4.291B` cloud apps, `$4.844B` support, `$638B` RPO, `-$26B` QoQ, `$59.324B` H1 CapEx, `-$29.814B` H1 FCF, `-$24.418B` Q2 FCF, `$20B` Q2 capital raise, `US$116` equity offering, `-$5B` H2 FCF guide, `>$90B` FY27 rev guide, `≥$225B` FY30 target), and YoY percentage-point deltas (`-0.21pp`, `-1.94pp`, `-0.35pp`). Zero ungrounded or fabricated figures found.

## 2. Analytical Discipline & Iron Rules Check
- **SBC Treated as Real Cost**: Confirmed. True FCF (`FCF − SBC = -$28,497M` / `-285.0 億美元`) and `SBC / OCF = 15.05%` red flag are prominently featured in Hero KPI, Ch. 4, Ch. 6, and Fig. 4.
- **GAAP vs. Non-GAAP Discipline**: Confirmed. Ch. 3 explicitly flags the `863 bps` (`$1.91B`) gap between Q2 FY2027 GAAP (`33.64%`) and Non-GAAP (`42.27%`) operating margins, and anchors all valuation multiples strictly to US GAAP.
- **No "Fraud" Allegations**: Confirmed. All 5 red flags in Ch. 4 adhere strictly to the 4-part discipline (`現象 → 機理 → 正反兩解 → 下期驗證`).
- **Chicago Booth Blinded Pass & Bull/Bear Debate Calibration**: Confirmed. Pre-MD&A blinded score (`58/100`) and post-debate Risk Manager verdict (`64/100`, `Hold / 持有觀察`) are reconciled transparently in Hero `score_note` and Ch. 9.
- **Peer Data Transparency**: Confirmed. SAP ADR EV currency distortion (`305.59x` EV/EBIT in `yfinance`) is explicitly footnoted in Ch. 7 and excluded from Fig. 5 while preserving clean median benchmarks (`25.15x` EV/EBIT, `17.09x` EV/EBITDA).

## 3. Format & Visual Density Check
- **4-Format Deliverables**: All generated (`ORCL_2026全年_us_zh_report.pdf`, `ORCL_2026全年_us_zh_report.html`, `ORCL_甲骨文公司_2026全年_持有觀察_64分.md`, plus `report_zh_v1.md` and `charts_zh_v1.json`).
- **PDF Pagination**: 12 pages A4; average bottom blank `10.1%` (`≤ 18%` target), max bottom blank `28.5%` (`≤ 35%` target), zero tofu glyphs, all 5 ECharts vector SVGs rendered cleanly.

## 4. Audit Verdict
**`AUDIT_VERDICT: PASS`**
