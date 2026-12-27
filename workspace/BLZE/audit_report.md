## Verdict
AUDIT_VERDICT: PASS

*This audit uses a deterministic verification script plus a same-family/different-model read-only auditor (Pro lead vs. Flash auditor), not a cross-vendor audit.*

## BLOCKER List
None

*(All 66 matched figures in `number_check.md`, all 11 unmatched narrative/footnote/delta figures, and all data series in `charts_zh_v1.json` reconcile cleanly against `verified_metrics.json`, `market_context.json`, `raw_edgar.json`, `forensic_findings.md`, `blinded_verdict.md`, and `risk_verdict.md` within `< 0.01` tolerance. US GAAP, `FCF − SBC`, 4-part anomaly discipline, `non_financial` sector calibration, blinded/risk-verdict alignment, Traditional Chinese v1.1 formatting, and zero A-share contamination checks all pass.)*

## WARNING
- **YE 2025 Finance Lease Exclusion in `verified_metrics.json` vs. L138 Footnote Disclosure**: `report_zh_v1.md` L92, L97, and L98 accurately report `verified_metrics.json` FY2025 `total_debt_incl_lease = 25.42` ($25.42M) and `net_debt = -25.96` (-$25.96M net cash), because `raw_edgar.json` only extracted XBRL operating lease liabilities (`$20.166M` non-current + `$5.253M` current = `$25.419M`). However, L138 separately discloses that YE 2025 **finance lease liabilities** totaled **`36.17 百萬美元`** (`$36.17M` in 10-K footnotes). Add a brief clarifying footnote to the Chapter 4 debt table (L97–L98) noting that the `$25.42M` XBRL debt figure reflects operating leases only and excludes `$36.17M` of finance lease obligations (which would shift YE 2025 from net cash to slight net debt).
- **Supplemental Table YoY Rounding Base (Iron Rule #1 Scope)**: In Chapters 3 and 6, four supplemental YoY cells not pre-computed in `verified_metrics.json["latest_yoy_growth"]` were calculated directly: `毛利 +28.05%` (matches both rounded and unrounded), `SBC -7.65%` (uses rounded `26.44 / 28.63 - 1`, vs. `-7.66%` unrounded), `CapEx +174.27%` (uses rounded `4.69 / 1.71 - 1`, vs. `+174.34%` unrounded), and `帳面 FCF +74.63%` (uses unrounded `raw_edgar.json` `18.850M / 10.794M - 1`, vs. `+74.70%` rounded). All are mathematically accurate for their respective bases, but mixing rounded vs. unrounded bases should be standardized.
- **Figure Numbering Order (`fig2` Before `fig1`)**: `report_zh_v1.md` embeds `[[fig:fig2]]` in Chapter 2 (L48) and `[[fig:fig1]]` in Chapter 3 (L70), causing `圖 2` to appear before `圖 1` in the rendered PDF/HTML. Swap the IDs/titles or adjust placement so figures appear in sequential order (`圖 1` → `圖 2` → `圖 3` → `圖 4` → `圖 5`).
- **Draft Status Wording in Appendix (L269)**: L269 currently reads `待於 Antigravity 執行 Finalize BLZE 完成獨立唯讀審計（us-auditor）與四格式最終交付`. Update this sentence after audit completion to reflect that the `us-auditor` read-only audit has been completed prior to final rendering.

## NOTE
- **Unsourced Peer Reference (L194)**: L194 references Cloudflare (`NET`) as having `78% 以上高毛利邊緣網路`, which is not contained in `market_context.json`, `verified_metrics.json`, or an explicit SEC filing citation for NET (Iron Rule #2). Either cite NET's filing or remove the specific `78%` figure.
- **Chart-Only Segment Bars (`fig2`)**: `charts_zh_v1.json` (`fig2`) includes `2025 年 10–12 月` segment bars (`21.3` for B2, `16.5` for Computer Backup) sourced to the Feb 23, 2026 earnings release, which do not appear in the `report_zh_v1.md` Chapter 2 table or `verified_metrics.json`. Adding a brief mention or Q4 2025 column note improves traceability.
- **Convertible Notes Net Carrying Value vs. Issuance Proceeds (L136 vs. L202)**: L92/L136 cite `194.5 百萬美元` (Sep 30, 2026 balance-sheet net carrying value) while L202 cites `淨募資約 194.3 百萬美元` (Aug 24, 2026 initial net proceeds). Explicitly labeling one as 帳面淨額 and the other as 發行淨募資額 avoids minor reader confusion.
- **Formatting Consistency & Visual Polish**:
  - In Chapter 4 (L108–L123), Red Flags 1–2 use `> [!WARN]` callouts while Red Flags 3–4 use bullet points; unifying all four as `> [!WARN]` or consistent blocks improves visual symmetry.
  - In `fig3` (`charts_zh_v1.json` L411), `淨債務` sets `label.position: "bottom"`, which works well for negative bars (`-2.47`, `-38.05`, `-25.96`) but places `0.47` (FY2022) slightly close to the x-axis label.
  - In `[[terms]]` (L255–L265), consider adding `ARR`、`NRR`、`DSO`、`WACC` to ensure full coverage of all abbreviations used in prose (`us-style-standard.md` Section 7).

## Numerical Verification Table
| # | Report Metric & Basis | Verified Value | Source File / Field | Status (PASS/FAIL) |
|---|---|---|---|---|
| 1 | FY2025 Revenue ($M / $B) | `145.84` / `0.146` (`1.46 億美元`) | `verified_metrics.json` `periods[3].scale_usd_m.revenue` / `scale_usd_b.revenue` | PASS |
| 2 | FY2025 Revenue YoY (%) | `+14.27%` | `verified_metrics.json` `latest_yoy_growth.revenue_yoy_pct` | PASS |
| 3 | FY2022–FY2024 Revenue ($M) | `85.16` / `102.02` / `127.63` | `verified_metrics.json` `periods[0..2].scale_usd_m.revenue` | PASS |
| 4 | FY2022–FY2025 Gross Profit ($M) | `43.86` / `49.86` / `69.34` / `88.79` | `verified_metrics.json` `periods[0..3].scale_usd_m.gross_profit` | PASS |
| 5 | FY2022–FY2025 Gross Margin (%) | `51.51%` / `48.87%` / `54.33%` / `60.89%` | `verified_metrics.json` `periods[0..3].margins_and_quality_pct.gross_margin_pct` | PASS |
| 6 | FY2022–FY2025 Operating Income ($M) | `-48.11` / `-57.91` / `-46.29` / `-23.62` | `verified_metrics.json` `periods[0..3].scale_usd_m.operating_income` | PASS |
| 7 | FY2025 Operating Income YoY (%) | `-48.97%` (loss narrowed 48.97%) | `verified_metrics.json` `latest_yoy_growth.operating_income_yoy_pct` | PASS |
| 8 | FY2022–FY2025 EBITDA ($M) | `-27.96` / `-32.99` / `-17.96` / `1.97` | `verified_metrics.json` `periods[0..3].scale_usd_m.ebitda` | PASS |
| 9 | FY2022–FY2025 Net Income ($M) & FY25 YoY | `-51.40` / `-59.71` / `-48.53` / `-25.61` (`-47.23%`) | `verified_metrics.json` `periods[0..3].scale_usd_m.net_income` / `net_income_yoy_pct` | PASS |
| 10 | FY2025 R&D % / SG&A % of Revenue | `31.62%` / `19.82%` | `verified_metrics.json` `periods[3].margins_and_quality_pct.{rd,sga}_pct_of_rev` | PASS |
| 11 | FY2022–FY2025 OCF ($M) & FY25 YoY | `-13.78` / `-7.35` / `12.51` / `23.54` (`+88.28%`) | `verified_metrics.json` `periods[0..3].scale_usd_m.ocf` / `ocf_yoy_pct` | PASS |
| 12 | FY2022–FY2025 Cash CapEx ($M) | `7.35` / `5.51` / `1.71` / `4.69` | `verified_metrics.json` `periods[0..3].scale_usd_m.capex` | PASS |
| 13 | FY2022–FY2025 Reported FCF ($M) | `-21.13` / `-12.86` / `10.79` / `18.85` | `verified_metrics.json` `periods[0..3].scale_usd_m.fcf_reported` | PASS |
| 14 | FY2022–FY2025 SBC ($M) & FY25 % Rev / % OCF | `17.05` / `25.18` / `28.63` / `26.44`; `18.13%` / `112.28%` | `verified_metrics.json` `periods[0..3].scale_usd_m.sbc` / `sbc_pct_of_*` | PASS |
| 15 | FY2022–FY2025 True FCF (`FCF − SBC`, $M) & YoY | `-38.18` / `-38.04` / `-17.83` / `-7.59` (`-57.46%`) | `verified_metrics.json` `periods[0..3].scale_usd_m.fcf_ex_sbc` / `fcf_ex_sbc_yoy_pct` | PASS |
| 16 | FY2022–FY2025 Diluted Shares (M) & FY25 YoY | `31.66` / `36.01` / `43.54` / `56.21` (`+29.09%`) | `verified_metrics.json` `periods[0..3].leverage_and_efficiency.diluted_shares_m` / `diluted_shares_yoy_pct` | PASS |
| 17 | FY2025 Buybacks ($M) | `1.98` | `verified_metrics.json` `periods[3].scale_usd_m.buybacks` | PASS |
| 18 | FY2025 Cash & ST Inv / Debt incl. Lease / Net Debt ($M) | `51.38` / `25.42` / `-25.96` | `verified_metrics.json` `periods[3].scale_usd_m.{total_cash_and_st_inv,total_debt_incl_lease,net_debt}` | PASS |
| 19 | FY2023–FY2025 Current Ratio / DSO (days) / CCC (days) | `0.67x, 1.10x, 1.07x` / `2.9, 5.2, 8.7` / `-10.9, -3.9, -1.5` | `verified_metrics.json` `periods[1..3].leverage_and_efficiency` | PASS |
| 20 | FY2025 CapEx / D&A & Goodwill/Intangibles % | `0.18x` / `0.0%` | `verified_metrics.json` `periods[3]` (`capex_to_da_x`, `goodwill_intang_pct_assets`) | PASS |
| 21 | Piotroski F-Score / Beneish M-Score / Sloan Accruals | `6 / 9` / `-2.96` (`DSRI 1.664`, `TATA -0.2563`) / `-27.28%` | `verified_metrics.json` `empirical_scores` | PASS |
| 22 | FY2025 ROIC / ROIIC / Novy-Marx Gross Profitability | `-32.59%` / `+101.27%` / `46.29%` (`28.77%` FY22) | `verified_metrics.json` `margins_and_quality_pct` & `empirical_scores.roiic_pct` | PASS |
| 23 | Share Price / Market Cap / EV (as of 2026-12-24) | `US$10.45` / `6.60 億美元` (`0.66B`) / `7.17 億美元` (`0.717B`) | `verified_metrics.json` `valuation_and_reverse_dcf` & `market_context.json` | PASS |
| 24 | 10Y Treasury Rf / Beta / Ke / Kd / WACC / Spread | `5.03%` / `1.63` / `13.20%` / `5.16%` / `12.90%` / `-45.49pp` | `verified_metrics.json` `valuation_and_reverse_dcf` | PASS |
| 25 | EV/Rev, EV/EBITDA, EV/Reported FCF, Forward P/E | `4.33x` / `364.57x` / `38.06x` / `33.71x` | `market_context.json` `ev_to_revenue` (`4.327`) & `verified_metrics.json` `multiples` / `peer_comparison` | PASS |
| 26 | Reported / True FCF Yield & Spread vs. 10Y | `2.85%` / `-1.15%` / `-6.18pp` | `verified_metrics.json` `valuation_and_reverse_dcf.multiples` | PASS |
| 27 | Reverse DCF Implied 5Y FCF CAGR (Reported / True) | `39.35%` / `null` (負值無法求解) | `verified_metrics.json` `valuation_and_reverse_dcf.reverse_dcf` | PASS |
| 28 | Peer Comparison Medians & BLZE Percentiles | Fwd P/E `34.44x (P50.0)`, EV/EBITDA `22.77x (P90.0)`, FCF Yield `3.49% (P50.0)`, Op Margin `11.70% (P10.0)`, Rev Gr `24.9% (P50.0)` | `verified_metrics.json` `peer_comparison.metrics` | PASS |
| 29 | Peer 1Y Trailing Returns (BLZE, DBX, BOX, DOCN, NET) | `+115.91%`, `+28.07%`, `+52.96%`, `+67.25%`, `+96.12%` | `market_context.json` `target` & `peers[*].trailing_returns_pct.1y` | PASS |
| 30 | Accounting Identity Gate (FY2022–FY2025) | `diff_usd = 0.0`, `tolerance = 1,000,000.0`, `PASS` | `verified_metrics.json` `identity_gate.by_period` | PASS |
| 31 | Blinded Score & Final Risk-Adjusted Score / Rating | `54 / 100` (Blinded) → `58 / 100` (`持有觀察`, Medium Conviction) | `blinded_verdict.md` & `risk_verdict.md` | PASS |
| 32 | Q3 2026 / Aug 2026 Convert / CoreWeave Footnote Figures | Rev `46.65M` (`+25.5%`), B2 `30.5M` (`+47%`), CoreWeave `335.1M` (`21.7M` warrants), Convert `201.25M` (`$21.94` / `$33.76`), Cash `230.2M`, Liabilities `346.3M` | `forensic_findings.md` & `risk_verdict.md` (10-Q / 8-K) | PASS |
