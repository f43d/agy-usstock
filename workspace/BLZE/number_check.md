# Deterministic Number Check: BLZE
- Total extracted figures: **77**
- Matched to verified JSON: **66** (85.7%)
- Needs auditor review (unmatched / narrative / footnote figures): **11**

## Unmatched Figures (Review in `us-auditor`)
| Line | Extracted | Status | Context |
|------|-----------|--------|---------|
| L19 | `3.35 億美元` | `UNMATCHED` | > - **核心理由**：Backblaze 正在上演強勁的 AI 基礎設施轉型——2025 全年營收按年增 14.27% 至 145.84 百萬美元（1.46 億美元），經營現金 |
| L38 | `60 億` | `UNMATCHED` | 依美股行業校準矩陣，Backblaze 歸類為雲端基礎設施與軟體服務商（non_financial），目前覆蓋逾 175 個國家、逾 500,000 名客戶，託管數據量突破 60  |
| L65 | `20.07pp` | `UNMATCHED` | / 營業利潤率 / -56.50% / -56.76% / -36.27% / **-16.20%** / +20.07pp / |
| L68 | `-1.36pp` | `UNMATCHED` | / 研發／銷管費用佔收入比 / 38.88% / 27.56% / 38.74% / 26.43% / 32.98% / 22.80% / **31.62% / 19.82%**  |
| L90 | `2.30 億美元` | `UNMATCHED` | > 本章一句話：2025 年底帳面仍維持 25.96 百萬美元淨現金，但 2026 年 8 月發行 2.01 億美元零息可轉債後，總負債在九個月內暴增逾兩倍至 346.3 百萬美元 |
| L123 | `US$33.76` | `UNMATCHED` | - **紅旗 4｜201.25 百萬美元可轉債與 CoreWeave 單一客戶集中度風險**：2026 年 8 月發行零息可轉債後，總負債增至 346.3 百萬美元，而 CoreW |
| L136 | `US$21.94` | `UNMATCHED` | / 0.00% 可轉換優先票據（2026 年 8 月發行） / **201.25 百萬美元**（淨額 194.5 百萬） / 2031 年 8 月到期；零現金利息；初始轉股價 US |
| L136 | `US$33.76` | `UNMATCHED` | / 0.00% 可轉換優先票據（2026 年 8 月發行） / **201.25 百萬美元**（淨額 194.5 百萬） / 2031 年 8 月到期；零現金利息；初始轉股價 US |
| L202 | `US$33.76` | `UNMATCHED` | 2. **發行 201.25 百萬美元 0.00% 可轉債並擴增信貸額度（2026 年 8 月 24 日）**：完成 2031 年到期零息可轉換優先票據私募（淨募資約 194.3  |
| L217 | `US$33.76` | `UNMATCHED` | / **多頭辯護（Bull，兩輪）** / 聚焦 B2 +47% 與 CoreWeave 3.35 億長約 / 主張 AI 容量層需求真實、2.30 億現金與 US$33.76 上 |
| L225 | `8 倍` | `UNMATCHED` | / **樂觀（Bull）** / 2027 年 B2 維持 40%+ 增速、CoreWeave 如期放量、單季 GAAP 營業利潤轉正且 SBC 佔比降至 15% 以下 / 擺脫高 |

## Verified Matches (Sample / Full)
| Line | Extracted | Matched Source Field | Context |
|------|-----------|----------------------|---------|
| L19 | `1.46 億美元` | `verified.periods[0].scale_usd_m.total_assets[100M] (1.52, rounded)` | > - **核心理由**：Backblaze 正在上演強勁的 AI 基礎設施轉型——2025 全年營收按年增 14.27% 至 145.84 百萬美元（1.46 億美元），經營現金 |
| L19 | `-45.49pp` | `verified.valuation_and_reverse_dcf.roic_minus_wacc_spread_pp (-45.49)` | > - **核心理由**：Backblaze 正在上演強勁的 AI 基礎設施轉型——2025 全年營收按年增 14.27% 至 145.84 百萬美元（1.46 億美元），經營現金 |
| L26 | `1.46 億美元` | `verified.periods[0].scale_usd_m.total_assets[100M] (1.52, rounded)` | / 綠 / 2025 全年總收入 / 1.46 億美元 / 按年 +14.27%（145.84 百萬美元），2026 年 7–9 月增速跳升至 +25.5% / |
| L28 | `-45.49pp` | `verified.valuation_and_reverse_dcf.roic_minus_wacc_spread_pp (-45.49)` | / 紅 / 投入資本回報率（ROIC） / -32.59% / 低於 WACC（12.9%）達 -45.49pp，惟增量 ROIIC 轉正至 +101.27% / |
| L31 | `33.71 倍` | `verified.peer_comparison.metrics.forward_pe.target (33.71)` | / 橙 / 遠期市盈率（Forward P/E） / 33.71 倍 / 處同業中位數（34.44 倍）第 50.0 百分位，惟帳面逆向 DCF 要求 39.35% 增速 / |
| L31 | `34.44 倍` | `verified.peer_comparison.metrics.forward_pe.peer_median (34.44)` | / 橙 / 遠期市盈率（Forward P/E） / 33.71 倍 / 處同業中位數（34.44 倍）第 50.0 百分位，惟帳面逆向 DCF 要求 39.35% 增速 / |
| L38 | `1.46 億美元` | `verified.periods[0].scale_usd_m.total_assets[100M] (1.52, rounded)` | 依美股行業校準矩陣，Backblaze 歸類為雲端基礎設施與軟體服務商（non_financial），目前覆蓋逾 175 個國家、逾 500,000 名客戶，託管數據量突破 60  |
| L50 | `US$6.00` | `verified.empirical_scores.piotroski_f_score.score (6.0)` | 推動 B2 加速突破的核心引擎有二：第一，**產品與定價升級**——公司於 2026 年 5 月 1 日將 B2 按量付費單價由每 TB 每月 US$6.00 調升至 US$6.9 |
| L50 | `US$6.95` | `market.target.fcf_yield_pct (6.88, rounded)` | 推動 B2 加速突破的核心引擎有二：第一，**產品與定價升級**——公司於 2026 年 5 月 1 日將 B2 按量付費單價由每 TB 每月 US$6.00 調升至 US$6.9 |
| L57 | `6.56pp` | `verified.valuation_and_reverse_dcf.market_cap_usd_b[100M] (6.6, rounded)` | 2025 全年 Backblaze 仍處於 GAAP 虧損階段，但營運槓桿改善顯著：GAAP 毛利達 **88.79 百萬美元**（毛利率 **60.89%**，按年 +6.56p |
| L63 | `6.56pp` | `verified.valuation_and_reverse_dcf.market_cap_usd_b[100M] (6.6, rounded)` | / 毛利率 / 51.51% / 48.87% / 54.33% / **60.89%** / +6.56pp / |
| L68 | `-2.98pp` | `verified.empirical_scores.beneish_m_score.m_score (-2.96, rounded)` | / 研發／銷管費用佔收入比 / 38.88% / 27.56% / 38.74% / 26.43% / 32.98% / 22.80% / **31.62% / 19.82%**  |
| L84 | `8.7 天` | `verified.periods[3].leverage_and_efficiency.dso_days (8.7)` | / 橙 / 應收帳款天數 DSO / 8.7 天 / 較 2024 年 5.2 天上升（DSRI 1.664），屬企業帳期客戶佔比提高 / |
| L85 | `0.18 倍` | `verified.periods[0].scale_usd_m.sbc[100M] (0.17)` | / 紅 / 資本開支／折舊攤銷 / 0.18 倍 / 帳面現金 CapEx 僅 4.69 百萬美元，因硬碟多採融資租賃表外化 / |
| L92 | `1.07 倍` | `verified.empirical_scores.beneish_m_score.components.AQI (1.078)` | 截至 2025 年 12 月 31 日（2025 財年 10-K），Backblaze 帳面現金及短期投資為 **51.38 百萬美元**，含租賃總債務為 **25.42 百萬美元 |
| L99 | `0.67x` | `verified.valuation_and_reverse_dcf.market_cap_usd_b (0.66)` | / 流動比率（倍） / 0.67x / 1.10x / **1.07x** / 2026 年發債後短期流動性大幅改善 / |
| L99 | `1.10x` | `verified.empirical_scores.beneish_m_score.components.AQI (1.078, rounded)` | / 流動比率（倍） / 0.67x / 1.10x / **1.07x** / 2026 年發債後短期流動性大幅改善 / |
| L99 | `1.07x` | `verified.empirical_scores.beneish_m_score.components.AQI (1.078)` | / 流動比率（倍） / 0.67x / 1.10x / **1.07x** / 2026 年發債後短期流動性大幅改善 / |
| L100 | `2.9 天` | `verified.valuation_and_reverse_dcf.multiples.fcf_reported_yield_pct (2.85, rounded)` | / 應收帳款／DSO（天） / 0.80 / 2.9 天 / 1.83 / 5.2 天 / **3.48 / 8.7 天** / 隨企業客戶擴大，帳期由信用卡預付轉向發票結算 / |
| L100 | `5.2 天` | `verified.valuation_and_reverse_dcf.after_tax_cost_of_debt_pct (5.16, rounded)` | / 應收帳款／DSO（天） / 0.80 / 2.9 天 / 1.83 / 5.2 天 / **3.48 / 8.7 天** / 隨企業客戶擴大，帳期由信用卡預付轉向發票結算 / |
| L100 | `8.7 天` | `verified.periods[3].leverage_and_efficiency.dso_days (8.7)` | / 應收帳款／DSO（天） / 0.80 / 2.9 天 / 1.83 / 5.2 天 / **3.48 / 8.7 天** / 隨企業客戶擴大，帳期由信用卡預付轉向發票結算 / |
| L101 | `-10.9 天` | `verified.periods[1].leverage_and_efficiency.cash_conversion_cycle_days (-10.9)` | / 現金轉換週期 CCC（天） / -10.9 天 / -3.9 天 / **-1.5 天** / 仍維持微幅負週期，但優勢較 2022 年（-25.3 天）收斂 / |
| L101 | `-3.9 天` | `verified.periods[2].leverage_and_efficiency.cash_conversion_cycle_days (-3.9)` | / 現金轉換週期 CCC（天） / -10.9 天 / -3.9 天 / **-1.5 天** / 仍維持微幅負週期，但優勢較 2022 年（-25.3 天）收斂 / |
| L101 | `-1.5 天` | `verified.periods[3].leverage_and_efficiency.cash_conversion_cycle_days (-1.5)` | / 現金轉換週期 CCC（天） / -10.9 天 / -3.9 天 / **-1.5 天** / 仍維持微幅負週期，但優勢較 2022 年（-25.3 天）收斂 / |
| L101 | `-25.3 天` | `verified.periods[0].leverage_and_efficiency.cash_conversion_cycle_days (-25.3)` | / 現金轉換週期 CCC（天） / -10.9 天 / -3.9 天 / **-1.5 天** / 仍維持微幅負週期，但優勢較 2022 年（-25.3 天）收斂 / |
| L110 | `6.56pp` | `verified.valuation_and_reverse_dcf.market_cap_usd_b[100M] (6.6, rounded)` | > - **現象**：2025 財年 10-K（附註 6）揭露，自 2025 年 4 月 1 日起，公司將數據中心硬碟與伺服器之估計耐用年限由原本 3–5 年統一延長至 6 年；同 |
| L116 | `0.18 倍` | `verified.periods[0].scale_usd_m.sbc[100M] (0.17)` | > **紅旗 2｜融資租賃與資本化軟體掩蓋真實資本開支強度（CapEx / D&A 僅 0.18 倍）** |
| L117 | `0.18 倍` | `verified.periods[0].scale_usd_m.sbc[100M] (0.17)` | > - **現象**：2025 全年帳面現金資本開支僅 **4.69 百萬美元**（僅為折舊攤銷的 **0.18 倍**），但融資現金流中的「融資租賃本金償還」高達 18.16 百 |
| L122 | `2 億美元` | `verified.periods[3].scale_usd_m.ebitda (1.97, rounded)` | - **紅旗 3｜股權激勵（SBC）長期吞噬 100% 以上經營現金流，疊加客戶認股權證稀釋**：2025 全年 SBC 達 **26.44 百萬美元**（佔營收 **18.13% |
| L128 | `-45.49pp` | `verified.valuation_and_reverse_dcf.roic_minus_wacc_spread_pp (-45.49)` | > 本章一句話：2025 全年 ROIC（-32.59%）遠低於高達 12.9% 的加權平均資本成本（利差 -45.49pp），但邊際增量回報（ROIIC +101.27%）已現轉 |
| L130 | `-45.49pp` | `verified.valuation_and_reverse_dcf.roic_minus_wacc_spread_pp (-45.49)` | 衡量基礎設施型雲端企業的核心標尺是 **ROIC − WACC 利差**。2022 至 2025 財年，Backblaze 因尚未跨越規模損益兩平點，ROIC 雖由 -107.72 |
| L166 | `US$23.99` | `market.target.fifty_two_week_high (23.99)` | > 本章一句話：股價自 52 週高點 US$23.99 回檔 56% 至 US$10.45 後，EV/收入（4.33 倍）與遠期市盈率（33.71 倍）看似回到同業中位數；但因真實 |
| L166 | `US$10.45` | `verified.valuation_and_reverse_dcf.price_usd (10.45)` | > 本章一句話：股價自 52 週高點 US$23.99 回檔 56% 至 US$10.45 後，EV/收入（4.33 倍）與遠期市盈率（33.71 倍）看似回到同業中位數；但因真實 |
| L166 | `4.33 倍` | `verified.peer_comparison.metrics.fcf_yield_pct.peer_mean (4.34)` | > 本章一句話：股價自 52 週高點 US$23.99 回檔 56% 至 US$10.45 後，EV/收入（4.33 倍）與遠期市盈率（33.71 倍）看似回到同業中位數；但因真實 |
| L166 | `33.71 倍` | `verified.peer_comparison.metrics.forward_pe.target (33.71)` | > 本章一句話：股價自 52 週高點 US$23.99 回檔 56% 至 US$10.45 後，EV/收入（4.33 倍）與遠期市盈率（33.71 倍）看似回到同業中位數；但因真實 |
| L172 | `33.71x` | `verified.peer_comparison.metrics.forward_pe.target (33.71)` | / **BLZE** / **Backblaze** / **10.45** / **6.60** / **33.71x** / **364.57x** / **2.85%** / |
| L172 | `364.57x` | `verified.valuation_and_reverse_dcf.multiples.ev_to_ebitda_x (364.57)` | / **BLZE** / **Backblaze** / **10.45** / **6.60** / **33.71x** / **364.57x** / **2.85%** / |
| L173 | `10.60x` | `verified.peer_comparison.metrics.forward_pe.peer_min (10.6)` | / DBX / Dropbox / 35.86 / 77.20 / 10.60x / 12.75x / 9.83% / 26.62% / 0.5% / +28.07% / |
| L173 | `12.75x` | `verified.peer_comparison.peers[0].ev_to_ebitda_x (12.75)` | / DBX / Dropbox / 35.86 / 77.20 / 10.60x / 12.75x / 9.83% / 26.62% / 0.5% / +28.07% / |
| L174 | `26.83x` | `verified.peer_comparison.peers[1].forward_pe (26.83)` | / BOX / Box / 46.01 / 63.59 / 26.83x / 48.67x / 6.07% / 10.90% / 10.6% / +52.96% / |
| L174 | `48.67x` | `verified.peer_comparison.metrics.ev_to_ebitda_x.peer_max (48.67)` | / BOX / Box / 46.01 / 63.59 / 26.83x / 48.67x / 6.07% / 10.90% / 10.6% / +52.96% / |
| L175 | `42.05x` | `verified.peer_comparison.peers[2].forward_pe (42.05)` | / DOCN / DigitalOcean / 82.82 / 97.72 / 42.05x / 32.78x / 0.90% / 12.49% / 39.9% / +67.25% |
| L175 | `32.78x` | `verified.peer_comparison.peers[2].ev_to_ebitda_x (32.78)` | / DOCN / DigitalOcean / 82.82 / 97.72 / 42.05x / 32.78x / 0.90% / 12.49% / 39.9% / +67.25% |
| L176 | `212.36x` | `verified.peer_comparison.metrics.forward_pe.peer_max (212.36)` | / NET / Cloudflare / 396.92 / 1,422.53 / 212.36x / 負值 / 0.56% / -7.89% / 39.2% / +96.12% / |
| L177 | `34.44x` | `verified.peer_comparison.metrics.forward_pe.peer_median (34.44)` | / **對照** / **同業中位數（BLZE 分位）** / — / — / **34.44x（P50.0）** / **22.77x（P90.0）** / **3.49%（P5 |
| L177 | `22.77x` | `verified.peer_comparison.metrics.ev_to_ebitda_x.peer_median (22.77)` | / **對照** / **同業中位數（BLZE 分位）** / — / — / **34.44x（P50.0）** / **22.77x（P90.0）** / **3.49%（P5 |
| L185 | `6.60 億` | `verified.valuation_and_reverse_dcf.market_cap_usd_b[100M] (6.6)` | / 市值／企業價值（EV） / 6.60 億／**7.17 億美元** / 2026 年 12 月 24 日 US$10.45 收盤口徑 / |
| L185 | `7.17 億美元` | `verified.valuation_and_reverse_dcf.enterprise_value_usd_b[100M] (7.17)` | / 市值／企業價值（EV） / 6.60 億／**7.17 億美元** / 2026 年 12 月 24 日 US$10.45 收盤口徑 / |
| L185 | `US$10.45` | `verified.valuation_and_reverse_dcf.price_usd (10.45)` | / 市值／企業價值（EV） / 6.60 億／**7.17 億美元** / 2026 年 12 月 24 日 US$10.45 收盤口徑 / |
| L187 | `US$3.26` | `market.target.fifty_two_week_low (3.261)` | / Beta／股權成本（Ke）／稅後債務成本（Kd） / 1.63 / 13.20% / 5.16% / 高波動小盤股（52 週區間 US$3.26–US$23.99）推升資金成本 |
| L187 | `US$23.99` | `market.target.fifty_two_week_high (23.99)` | / Beta／股權成本（Ke）／稅後債務成本（Kd） / 1.63 / 13.20% / 5.16% / 高波動小盤股（52 週區間 US$3.26–US$23.99）推升資金成本 |
| L188 | `-45.49pp` | `verified.valuation_and_reverse_dcf.roic_minus_wacc_spread_pp (-45.49)` | / **加權平均資本成本（WACC）** / **12.90%** / **ROIC（-32.59%）− WACC ＝ -45.49pp（尚未賺回資金成本）** / |
| L189 | `4.33x` | `verified.peer_comparison.metrics.fcf_yield_pct.peer_mean (4.34)` | / EV/收入｜EV/帳面自由現金流 / **4.33x**｜**38.06x** / EV/EBITDA 高達 364.57x（因 2025 年 EBITDA 剛翻正至 1.97 |
| L189 | `38.06x` | `verified.valuation_and_reverse_dcf.multiples.ev_to_fcf_reported_x (38.06)` | / EV/收入｜EV/帳面自由現金流 / **4.33x**｜**38.06x** / EV/EBITDA 高達 364.57x（因 2025 年 EBITDA 剛翻正至 1.97 |
| L189 | `364.57x` | `verified.valuation_and_reverse_dcf.multiples.ev_to_ebitda_x (364.57)` | / EV/收入｜EV/帳面自由現金流 / **4.33x**｜**38.06x** / EV/EBITDA 高達 364.57x（因 2025 年 EBITDA 剛翻正至 1.97 |
| L190 | `-6.18pp` | `verified.valuation_and_reverse_dcf.multiples.fcf_ex_sbc_yield_vs_10y_pp (-6.18)` | / 帳面／真實自由現金流收益率 / **2.85%／-1.15%** / 真實 FCF 收益率低於 10 年期美債達 **-6.18pp** / |
| L199 | `US$23.99` | `market.target.fifty_two_week_high (23.99)` | > 本章一句話：2026 年是 Backblaze 商業命運的轉折年——上半年靠 B2 漲價與 CoreWeave 3.35 億美元合約將股價推上 US$23.99，下半年則因發行 |
| L199 | `US$10.45` | `verified.valuation_and_reverse_dcf.price_usd (10.45)` | > 本章一句話：2026 年是 Backblaze 商業命運的轉折年——上半年靠 B2 漲價與 CoreWeave 3.35 億美元合約將股價推上 US$23.99，下半年則因發行 |
| L204 | `US$6.00` | `verified.empirical_scores.piotroski_f_score.score (6.0)` | 4. **2026 年 5 月 1 日調漲 B2 儲存定價並推出 AI 新品**：B2 按量儲存單價由 US$6.00 調升至 US$6.95/TB/月（+15.8%）並取消 AP |
| L204 | `US$6.95` | `market.target.fcf_yield_pct (6.88, rounded)` | 4. **2026 年 5 月 1 日調漲 B2 儲存定價並推出 AI 新品**：B2 按量儲存單價由 US$6.00 調升至 US$6.95/TB/月（+15.8%）並取消 AP |
| L217 | `4.33x` | `verified.peer_comparison.metrics.fcf_yield_pct.peer_mean (4.34)` | / **多頭辯護（Bull，兩輪）** / 聚焦 B2 +47% 與 CoreWeave 3.35 億長約 / 主張 AI 容量層需求真實、2.30 億現金與 US$33.76 上 |
| L243 | `US$0.0` | `verified.identity_gate.by_period.FY2022[0].diff_usd (0.0)` | / 2022 全年（截至 2022-12-31） / 差異 US$0.0 / 1,000,000.0 / **PASS** / |
| L244 | `US$0.0` | `verified.identity_gate.by_period.FY2022[0].diff_usd (0.0)` | / 2023 全年（截至 2023-12-31） / 差異 US$0.0 / 1,000,000.0 / **PASS** / |
| L245 | `US$0.0` | `verified.identity_gate.by_period.FY2022[0].diff_usd (0.0)` | / 2024 全年（截至 2024-12-31） / 差異 US$0.0 / 1,000,000.0 / **PASS** / |
| L246 | `US$0.0` | `verified.identity_gate.by_period.FY2022[0].diff_usd (0.0)` | / 2025 全年（截至 2025-12-31） / 差異 US$0.0 / 1,000,000.0 / **PASS** / |
| L251 | `US$10.45` | `verified.valuation_and_reverse_dcf.price_usd (10.45)` | - **行情與口徑說明**：行情基準 `workspace/BLZE/market_context.json`（`2026-12-27T09:58:35Z`，股價基準 2026-1 |
