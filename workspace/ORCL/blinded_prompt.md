# Chicago Booth Blinded Numeric Pass (Pre-MD&A)

You are evaluating an **anonymized US-listed company (`ANONYMIZED_US_EQUITY`)** using **strictly numeric financial statements and peer percentiles**. Do **NOT** attempt to guess the company name, brand, or calendar year, and do **NOT** read `filing_excerpts.md` or market news until this pass is saved.

## Instructions
Using only `blinded_metrics.json` below, write `blinded_verdict.md` covering:
1. **Financial Trajectory (`Year T-k` -> `Year T`)**: Revenue/EBIT/FCF-ex-SBC growth direction, margin expansion or compression, and working-capital drift (`DSO`, `DIO`, `CCC`).
2. **Earnings & Cash Quality**: Interpret Piotroski F-Score, Beneish M-Score, Sloan Accruals, `SBC / OCF`, and `FCF-ex-SBC / Net Income`.
3. **Capital Allocation & Economic Moat**: Assess `ROIC - WACC` spread, `ROIIC`, `CapEx / D&A`, leverage, and net share count trend.
4. **Valuation & Expectations Risk**: Compare `EV/EBIT`, `FCF Yield`, and Peer Percentile Ranks against the Reverse DCF implied 5-year FCF-ex-SBC CAGR.
5. **Blinded Preliminary Stance**: Assign a purely numeric preliminary rating (`Attractive` / `Fairly Valued` / `Expensive` / `Avoid`), a `0-100` numeric quality score, and **3 forensic questions** that MD&A & footnotes must answer once unblinded.

## Anonymized Financial Payload

```json
{
  "meta": {
    "entity_id": "ANONYMIZED_US_EQUITY",
    "accounting_standard": "US GAAP",
    "sector_module": "non_financial",
    "currency": "USD"
  },
  "identity_gate": {
    "overall_status": "PASS",
    "by_period": {
      "Year T-3": [
        {
          "check": "Balance Sheet Identity (Assets == Liabilities + Equity)",
          "diff_usd": 0.0,
          "tolerance_usd": 134384000.0,
          "status": "PASS"
        }
      ],
      "Year T-2": [
        {
          "check": "Balance Sheet Identity (Assets == Liabilities + Equity)",
          "diff_usd": 0.0,
          "tolerance_usd": 140976000.0,
          "status": "PASS"
        }
      ],
      "Year T-1": [
        {
          "check": "Balance Sheet Identity (Assets == Liabilities + Equity)",
          "diff_usd": 0.0,
          "tolerance_usd": 168361000.0,
          "status": "PASS"
        }
      ],
      "Year T": [
        {
          "check": "Balance Sheet Identity (Assets == Liabilities + Equity)",
          "diff_usd": 0.0,
          "tolerance_usd": 261759000.0,
          "status": "PASS"
        }
      ]
    }
  },
  "latest_yoy_growth": {
    "revenue_yoy_pct": 17.35,
    "operating_income_yoy_pct": 16.56,
    "net_income_yoy_pct": 37.32,
    "ocf_yoy_pct": 53.58,
    "fcf_ex_sbc_yoy_pct": 462.29,
    "diluted_shares_yoy_pct": 1.67
  },
  "empirical_scores": {
    "piotroski_f_score": {
      "score": 5,
      "max_score": 9,
      "band": "Neutral (4-6)",
      "signals": {
        "F1_positive_roa": 1,
        "F2_positive_ocf": 1,
        "F3_roa_improving": 0,
        "F4_accrual_quality_ocf_gt_ni": 1,
        "F5_lower_leverage": 1,
        "F6_higher_current_ratio": 1,
        "F7_no_share_dilution": 0,
        "F8_higher_gross_margin": 0,
        "F9_higher_asset_turnover": 0
      }
    },
    "beneish_m_score": {
      "m_score": -2.609,
      "threshold": -1.78,
      "flag": "NORMAL",
      "components": {
        "DSRI": 1.034,
        "GMI": 1.0,
        "AQI": 0.739,
        "SGI": 1.173,
        "DEPI": 1.152,
        "SGAI": 0.861,
        "LVGI": 0.953,
        "TATA": -0.0569
      }
    },
    "sloan_accruals_pct": -6.92,
    "sloan_accruals_flag": "NORMAL",
    "roiic_pct": 4.2
  },
  "valuation_and_reverse_dcf": {
    "market_cap_usd_b": 370.643,
    "enterprise_value_usd_b": 529.191,
    "risk_free_rate_10y_pct": 5.01,
    "beta_used": 1.81,
    "cost_of_equity_pct": 14.08,
    "after_tax_cost_of_debt_pct": 3.96,
    "wacc_pct": 11.03,
    "roic_minus_wacc_spread_pp": -1.47,
    "multiples": {
      "ev_to_ebit_x": 25.68,
      "ev_to_ebitda_x": 18.75,
      "ev_to_fcf_reported_x": null,
      "ev_to_fcf_ex_sbc_x": null,
      "fcf_reported_yield_pct": -6.39,
      "fcf_ex_sbc_yield_pct": -7.69,
      "fcf_ex_sbc_yield_vs_10y_pp": -12.7
    },
    "reverse_dcf": {
      "horizon_years": 5,
      "terminal_growth_pct": 2.5,
      "implied_5y_cagr_reported_fcf_pct": null,
      "implied_5y_cagr_fcf_ex_sbc_pct": null
    }
  },
  "peer_comparison": {
    "peer_count": 5,
    "peer_tickers": [
      "Peer_1",
      "Peer_2",
      "Peer_3",
      "Peer_4",
      "Peer_5"
    ],
    "metrics": {
      "ev_to_ebit_x": {
        "target": 25.68,
        "peer_count": 5,
        "peer_median": 25.15,
        "peer_mean": 80.41,
        "peer_min": 16.72,
        "peer_max": 305.59,
        "direction": "lower_is_cheaper",
        "target_percentile_rank": 58.3,
        "vs_peer_median_pct": 2.11
      },
      "ev_to_ebitda_x": {
        "target": 18.75,
        "peer_count": 5,
        "peer_median": 17.09,
        "peer_mean": 66.32,
        "peer_min": 12.07,
        "peer_max": 266.16,
        "direction": "lower_is_cheaper",
        "target_percentile_rank": 58.3,
        "vs_peer_median_pct": 9.71
      },
      "trailing_pe": {
        "target": 20.64,
        "peer_count": 5,
        "peer_median": 23.95,
        "peer_mean": 21.77,
        "peer_min": 13.79,
        "peer_max": 25.08,
        "direction": "lower_is_cheaper",
        "target_percentile_rank": 25.0,
        "vs_peer_median_pct": -13.82
      },
      "forward_pe": {
        "target": 10.86,
        "peer_count": 5,
        "peer_median": 21.18,
        "peer_mean": 19.19,
        "peer_min": 9.61,
        "peer_max": 24.96,
        "direction": "lower_is_cheaper",
        "target_percentile_rank": 25.0,
        "vs_peer_median_pct": -48.73
      },
      "fcf_yield_pct": {
        "target": -6.39,
        "peer_count": 5,
        "peer_median": 4.32,
        "peer_mean": 4.36,
        "peer_min": -1.18,
        "peer_max": 13.93,
        "direction": "higher_is_cheaper",
        "target_percentile_rank": 8.3,
        "vs_peer_median_pp": -10.71
      },
      "operating_margin_pct": {
        "target": 30.59,
        "peer_count": 5,
        "peer_median": 21.49,
        "peer_mean": 25.84,
        "peer_min": 13.09,
        "peer_max": 47.1,
        "direction": "higher_is_better",
        "target_percentile_rank": 75.0,
        "vs_peer_median_pp": 9.1
      },
      "revenue_growth_pct": {
        "target": 37.6,
        "peer_count": 5,
        "peer_median": 13.2,
        "peer_mean": 12.44,
        "peer_min": 4.7,
        "peer_max": 18.8,
        "direction": "higher_is_better",
        "target_percentile_rank": 91.7,
        "vs_peer_median_pp": 24.4
      }
    },
    "peers": [
      {
        "market_cap_usd_b": 3407.955,
        "ev_to_ebit_x": 21.31,
        "ev_to_ebitda_x": 16.91,
        "trailing_pe": 23.95,
        "forward_pe": 18.94,
        "fcf_yield_pct": 0.09,
        "operating_margin_pct": 47.1,
        "revenue_growth_pct": 18.8,
        "peer_id": "Peer_1"
      },
      {
        "market_cap_usd_b": 232.411,
        "ev_to_ebit_x": 305.59,
        "ev_to_ebitda_x": 266.16,
        "trailing_pe": 25.08,
        "forward_pe": 21.25,
        "fcf_yield_pct": 4.32,
        "operating_margin_pct": 29.12,
        "revenue_growth_pct": 13.2,
        "peer_id": "Peer_2"
      },
      {
        "market_cap_usd_b": 123.133,
        "ev_to_ebit_x": 16.72,
        "ev_to_ebitda_x": 12.07,
        "trailing_pe": 13.79,
        "forward_pe": 9.61,
        "fcf_yield_pct": 13.93,
        "operating_margin_pct": 21.49,
        "revenue_growth_pct": 13.4,
        "peer_id": "Peer_3"
      },
      {
        "market_cap_usd_b": 265.352,
        "ev_to_ebit_x": 25.15,
        "ev_to_ebitda_x": 19.36,
        "trailing_pe": 23.96,
        "forward_pe": 21.18,
        "fcf_yield_pct": 4.66,
        "operating_margin_pct": 18.38,
        "revenue_growth_pct": 4.7,
        "peer_id": "Peer_4"
      },
      {
        "market_cap_usd_b": 2950.148,
        "ev_to_ebit_x": 33.3,
        "ev_to_ebitda_x": 17.09,
        "trailing_pe": 22.06,
        "forward_pe": 24.96,
        "fcf_yield_pct": -1.18,
        "operating_margin_pct": 13.09,
        "revenue_growth_pct": 12.1,
        "peer_id": "Peer_5"
      }
    ]
  },
  "periods": [
    {
      "period_id": "Year T-3",
      "scale_usd_m": {
        "revenue": 49954.0,
        "gross_profit": null,
        "operating_income": 13093.0,
        "ebitda": 15619.0,
        "net_income": 8503.0,
        "ocf": 17165.0,
        "capex": 8695.0,
        "sbc": 3547.0,
        "fcf_reported": 8470.0,
        "fcf_ex_sbc": 4923.0,
        "buybacks": 1300.0,
        "dividends_paid": 3668.0,
        "total_cash_and_st_inv": 10187.0,
        "accounts_receivable": 6915.0,
        "vendor_non_trade_receivables": null,
        "total_debt_incl_lease": 95346.0,
        "net_debt": 85159.0,
        "total_assets": 134384.0,
        "total_equity": 1073.0,
        "invested_capital": 86232.0,
        "nopat": 10343.47
      },
      "scale_usd_b": {
        "revenue": 49.954,
        "operating_income": 13.093,
        "net_income": 8.503,
        "ocf": 17.165,
        "fcf_reported": 8.47,
        "fcf_ex_sbc": 4.923,
        "net_debt": 85.159
      },
      "margins_and_quality_pct": {
        "gross_margin_pct": null,
        "operating_margin_pct": 26.21,
        "net_margin_pct": 17.02,
        "rd_pct_of_rev": 17.26,
        "sga_pct_of_rev": 3.16,
        "effective_tax_rate_pct": 21.0,
        "fcf_reported_margin_pct": 16.96,
        "fcf_ex_sbc_margin_pct": 9.86,
        "sbc_pct_of_rev": 7.1,
        "sbc_pct_of_ocf": 20.66,
        "sbc_ocf_red_flag": true,
        "fcf_ex_sbc_conversion_pct": 57.9,
        "gross_profitability_novy_marx_pct": null,
        "roic_pct": 11.99,
        "goodwill_intang_pct_assets": 46.33
      },
      "leverage_and_efficiency": {
        "current_ratio": 0.91,
        "net_debt_to_ebitda": 5.45,
        "interest_coverage_x": 3.74,
        "capex_to_da_x": 3.44,
        "negative_equity_flag": false,
        "dso_days": 50.5,
        "total_receivables_days": null,
        "dio_days": null,
        "dpo_days": null,
        "cash_conversion_cycle_days": 50.5,
        "diluted_shares_m": 2766.0
      }
    },
    {
      "period_id": "Year T-2",
      "scale_usd_m": {
        "revenue": 52961.0,
        "gross_profit": null,
        "operating_income": 15353.0,
        "ebitda": 18482.0,
        "net_income": 10467.0,
        "ocf": 18673.0,
        "capex": 6866.0,
        "sbc": 3974.0,
        "fcf_reported": 11807.0,
        "fcf_ex_sbc": 7833.0,
        "buybacks": 1202.0,
        "dividends_paid": 4391.0,
        "total_cash_and_st_inv": 10661.0,
        "accounts_receivable": 7874.0,
        "vendor_non_trade_receivables": null,
        "total_debt_incl_lease": 94414.0,
        "net_debt": 83753.0,
        "total_assets": 140976.0,
        "total_equity": 8704.0,
        "invested_capital": 92457.0,
        "nopat": 12128.87
      },
      "scale_usd_b": {
        "revenue": 52.961,
        "operating_income": 15.353,
        "net_income": 10.467,
        "ocf": 18.673,
        "fcf_reported": 11.807,
        "fcf_ex_sbc": 7.833,
        "net_debt": 83.753
      },
      "margins_and_quality_pct": {
        "gross_margin_pct": null,
        "operating_margin_pct": 28.99,
        "net_margin_pct": 19.76,
        "rd_pct_of_rev": 16.83,
        "sga_pct_of_rev": 2.92,
        "effective_tax_rate_pct": 21.0,
        "fcf_reported_margin_pct": 22.29,
        "fcf_ex_sbc_margin_pct": 14.79,
        "sbc_pct_of_rev": 7.5,
        "sbc_pct_of_ocf": 21.28,
        "sbc_ocf_red_flag": true,
        "fcf_ex_sbc_conversion_pct": 74.84,
        "gross_profitability_novy_marx_pct": null,
        "roic_pct": 13.12,
        "goodwill_intang_pct_assets": 44.14
      },
      "leverage_and_efficiency": {
        "current_ratio": 0.72,
        "net_debt_to_ebitda": 4.53,
        "interest_coverage_x": 4.37,
        "capex_to_da_x": 2.19,
        "negative_equity_flag": false,
        "dso_days": 54.3,
        "total_receivables_days": null,
        "dio_days": null,
        "dpo_days": null,
        "cash_conversion_cycle_days": 54.3,
        "diluted_shares_m": 2823.0
      }
    },
    {
      "period_id": "Year T-1",
      "scale_usd_m": {
        "revenue": 57399.0,
        "gross_profit": null,
        "operating_income": 17678.0,
        "ebitda": 21545.0,
        "net_income": 12443.0,
        "ocf": 20821.0,
        "capex": 21215.0,
        "sbc": 4674.0,
        "fcf_reported": -394.0,
        "fcf_ex_sbc": -5068.0,
        "buybacks": 600.0,
        "dividends_paid": 4743.0,
        "total_cash_and_st_inv": 11203.0,
        "accounts_receivable": 8558.0,
        "vendor_non_trade_receivables": null,
        "total_debt_incl_lease": 106018.0,
        "net_debt": 94815.0,
        "total_assets": 168361.0,
        "total_equity": 20451.0,
        "invested_capital": 115266.0,
        "nopat": 13965.62
      },
      "scale_usd_b": {
        "revenue": 57.399,
        "operating_income": 17.678,
        "net_income": 12.443,
        "ocf": 20.821,
        "fcf_reported": -0.394,
        "fcf_ex_sbc": -5.068,
        "net_debt": 94.815
      },
      "margins_and_quality_pct": {
        "gross_margin_pct": null,
        "operating_margin_pct": 30.8,
        "net_margin_pct": 21.68,
        "rd_pct_of_rev": 17.18,
        "sga_pct_of_rev": 2.79,
        "effective_tax_rate_pct": 21.0,
        "fcf_reported_margin_pct": -0.69,
        "fcf_ex_sbc_margin_pct": -8.83,
        "sbc_pct_of_rev": 8.14,
        "sbc_pct_of_ocf": 22.45,
        "sbc_ocf_red_flag": true,
        "fcf_ex_sbc_conversion_pct": -40.73,
        "gross_profitability_novy_marx_pct": null,
        "roic_pct": 12.12,
        "goodwill_intang_pct_assets": 36.95
      },
      "leverage_and_efficiency": {
        "current_ratio": 0.75,
        "net_debt_to_ebitda": 4.4,
        "interest_coverage_x": 4.94,
        "capex_to_da_x": 5.49,
        "negative_equity_flag": false,
        "dso_days": 54.4,
        "total_receivables_days": null,
        "dio_days": null,
        "dpo_days": null,
        "cash_conversion_cycle_days": 54.4,
        "diluted_shares_m": 2866.0
      }
    },
    {
      "period_id": "Year T",
      "scale_usd_m": {
        "revenue": 67357.0,
        "gross_profit": null,
        "operating_income": 20606.0,
        "ebitda": 28229.0,
        "net_income": 17087.0,
        "ocf": 31977.0,
        "capex": 55663.0,
        "sbc": 4811.0,
        "fcf_reported": -23686.0,
        "fcf_ex_sbc": -28497.0,
        "buybacks": 95.0,
        "dividends_paid": 5787.0,
        "total_cash_and_st_inv": 31894.0,
        "accounts_receivable": 10385.0,
        "vendor_non_trade_receivables": null,
        "total_debt_incl_lease": 159731.0,
        "net_debt": 127837.0,
        "total_assets": 261759.0,
        "total_equity": 42508.0,
        "invested_capital": 170345.0,
        "nopat": 16278.74
      },
      "scale_usd_b": {
        "revenue": 67.357,
        "operating_income": 20.606,
        "net_income": 17.087,
        "ocf": 31.977,
        "fcf_reported": -23.686,
        "fcf_ex_sbc": -28.497,
        "net_debt": 127.837
      },
      "margins_and_quality_pct": {
        "gross_margin_pct": null,
        "operating_margin_pct": 30.59,
        "net_margin_pct": 25.37,
        "rd_pct_of_rev": 15.25,
        "sga_pct_of_rev": 2.4,
        "effective_tax_rate_pct": 21.0,
        "fcf_reported_margin_pct": -35.16,
        "fcf_ex_sbc_margin_pct": -42.31,
        "sbc_pct_of_rev": 7.14,
        "sbc_pct_of_ocf": 15.05,
        "sbc_ocf_red_flag": true,
        "fcf_ex_sbc_conversion_pct": -166.78,
        "gross_profitability_novy_marx_pct": null,
        "roic_pct": 9.56,
        "goodwill_intang_pct_assets": 23.79
      },
      "leverage_and_efficiency": {
        "current_ratio": 1.12,
        "net_debt_to_ebitda": 4.53,
        "interest_coverage_x": 4.48,
        "capex_to_da_x": 7.3,
        "negative_equity_flag": false,
        "dso_days": 56.3,
        "total_receivables_days": null,
        "dio_days": null,
        "dpo_days": null,
        "cash_conversion_cycle_days": 56.3,
        "diluted_shares_m": 2914.0
      }
    }
  ]
}
```
