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
          "tolerance_usd": 1000000.0,
          "status": "PASS"
        }
      ],
      "Year T-2": [
        {
          "check": "Balance Sheet Identity (Assets == Liabilities + Equity)",
          "diff_usd": 0.0,
          "tolerance_usd": 1000000.0,
          "status": "PASS"
        }
      ],
      "Year T-1": [
        {
          "check": "Balance Sheet Identity (Assets == Liabilities + Equity)",
          "diff_usd": 0.0,
          "tolerance_usd": 1000000.0,
          "status": "PASS"
        }
      ],
      "Year T": [
        {
          "check": "Balance Sheet Identity (Assets == Liabilities + Equity)",
          "diff_usd": 0.0,
          "tolerance_usd": 1000000.0,
          "status": "PASS"
        }
      ]
    }
  },
  "latest_yoy_growth": {
    "revenue_yoy_pct": 14.27,
    "operating_income_yoy_pct": -48.97,
    "net_income_yoy_pct": -47.23,
    "ocf_yoy_pct": 88.28,
    "fcf_ex_sbc_yoy_pct": -57.46,
    "diluted_shares_yoy_pct": 29.09
  },
  "empirical_scores": {
    "piotroski_f_score": {
      "score": 6,
      "max_score": 9,
      "band": "Neutral (4-6)",
      "signals": {
        "F1_positive_roa": 0,
        "F2_positive_ocf": 1,
        "F3_roa_improving": 1,
        "F4_accrual_quality_ocf_gt_ni": 1,
        "F5_lower_leverage": 1,
        "F6_higher_current_ratio": 0,
        "F7_no_share_dilution": 0,
        "F8_higher_gross_margin": 1,
        "F9_higher_asset_turnover": 1
      }
    },
    "beneish_m_score": {
      "m_score": -2.96,
      "threshold": -1.78,
      "flag": "NORMAL",
      "components": {
        "DSRI": 1.664,
        "GMI": 0.892,
        "AQI": 1.078,
        "SGI": 1.143,
        "DEPI": 1.0,
        "SGAI": 0.87,
        "LVGI": 1.049,
        "TATA": -0.2563
      }
    },
    "sloan_accruals_pct": -27.28,
    "sloan_accruals_flag": "NORMAL",
    "roiic_pct": 101.27
  },
  "valuation_and_reverse_dcf": {
    "market_cap_usd_b": 0.66,
    "enterprise_value_usd_b": 0.717,
    "risk_free_rate_10y_pct": 5.03,
    "beta_used": 1.63,
    "cost_of_equity_pct": 13.2,
    "after_tax_cost_of_debt_pct": 5.16,
    "wacc_pct": 12.9,
    "roic_minus_wacc_spread_pp": -45.49,
    "multiples": {
      "ev_to_ebit_x": null,
      "ev_to_ebitda_x": 364.57,
      "ev_to_fcf_reported_x": 38.06,
      "ev_to_fcf_ex_sbc_x": null,
      "fcf_reported_yield_pct": 2.85,
      "fcf_ex_sbc_yield_pct": -1.15,
      "fcf_ex_sbc_yield_vs_10y_pp": -6.18
    },
    "reverse_dcf": {
      "horizon_years": 5,
      "terminal_growth_pct": 2.5,
      "implied_5y_cagr_reported_fcf_pct": 39.35,
      "implied_5y_cagr_fcf_ex_sbc_pct": null
    }
  },
  "peer_comparison": {
    "peer_count": 4,
    "peer_tickers": [
      "Peer_1",
      "Peer_2",
      "Peer_3",
      "Peer_4"
    ],
    "metrics": {
      "ev_to_ebit_x": {
        "target": null,
        "peer_count": 3,
        "peer_median": 60.71,
        "peer_mean": 52.04,
        "peer_min": 15.7,
        "peer_max": 79.7,
        "direction": "lower_is_cheaper",
        "target_percentile_rank": null
      },
      "ev_to_ebitda_x": {
        "target": 364.57,
        "peer_count": 4,
        "peer_median": 22.77,
        "peer_mean": -5478.07,
        "peer_min": -22006.49,
        "peer_max": 48.67,
        "direction": "lower_is_cheaper",
        "target_percentile_rank": 90.0,
        "vs_peer_median_pct": 1501.1
      },
      "trailing_pe": {
        "target": null,
        "peer_count": 3,
        "peer_median": 57.51,
        "peer_mean": 120.83,
        "peer_min": 19.38,
        "peer_max": 285.59,
        "direction": "lower_is_cheaper",
        "target_percentile_rank": null
      },
      "forward_pe": {
        "target": 33.71,
        "peer_count": 4,
        "peer_median": 34.44,
        "peer_mean": 72.96,
        "peer_min": 10.6,
        "peer_max": 212.36,
        "direction": "lower_is_cheaper",
        "target_percentile_rank": 50.0,
        "vs_peer_median_pct": -2.12
      },
      "fcf_yield_pct": {
        "target": 2.85,
        "peer_count": 4,
        "peer_median": 3.49,
        "peer_mean": 4.34,
        "peer_min": 0.56,
        "peer_max": 9.83,
        "direction": "higher_is_cheaper",
        "target_percentile_rank": 50.0,
        "vs_peer_median_pp": -0.64
      },
      "operating_margin_pct": {
        "target": -16.2,
        "peer_count": 4,
        "peer_median": 11.7,
        "peer_mean": 10.53,
        "peer_min": -7.89,
        "peer_max": 26.62,
        "direction": "higher_is_better",
        "target_percentile_rank": 10.0,
        "vs_peer_median_pp": -27.9
      },
      "revenue_growth_pct": {
        "target": 25.5,
        "peer_count": 4,
        "peer_median": 24.9,
        "peer_mean": 22.55,
        "peer_min": 0.5,
        "peer_max": 39.9,
        "direction": "higher_is_better",
        "target_percentile_rank": 50.0,
        "vs_peer_median_pp": 0.6
      }
    },
    "peers": [
      {
        "market_cap_usd_b": 7.72,
        "ev_to_ebit_x": 15.7,
        "ev_to_ebitda_x": 12.75,
        "trailing_pe": 19.38,
        "forward_pe": 10.6,
        "fcf_yield_pct": 9.83,
        "operating_margin_pct": 26.62,
        "revenue_growth_pct": 0.5,
        "peer_id": "Peer_1"
      },
      {
        "market_cap_usd_b": 6.359,
        "ev_to_ebit_x": 60.71,
        "ev_to_ebitda_x": 48.67,
        "trailing_pe": 57.51,
        "forward_pe": 26.83,
        "fcf_yield_pct": 6.07,
        "operating_margin_pct": 10.9,
        "revenue_growth_pct": 10.6,
        "peer_id": "Peer_2"
      },
      {
        "market_cap_usd_b": 9.772,
        "ev_to_ebit_x": 79.7,
        "ev_to_ebitda_x": 32.78,
        "trailing_pe": 285.59,
        "forward_pe": 42.05,
        "fcf_yield_pct": 0.9,
        "operating_margin_pct": 12.49,
        "revenue_growth_pct": 39.9,
        "peer_id": "Peer_3"
      },
      {
        "market_cap_usd_b": 142.253,
        "ev_to_ebit_x": null,
        "ev_to_ebitda_x": -22006.49,
        "trailing_pe": null,
        "forward_pe": 212.36,
        "fcf_yield_pct": 0.56,
        "operating_margin_pct": -7.89,
        "revenue_growth_pct": 39.2,
        "peer_id": "Peer_4"
      }
    ]
  },
  "periods": [
    {
      "period_id": "Year T-3",
      "scale_usd_m": {
        "revenue": 85.16,
        "gross_profit": 43.86,
        "operating_income": -48.11,
        "ebitda": -27.96,
        "net_income": -51.4,
        "ocf": -13.78,
        "capex": 7.35,
        "sbc": 17.05,
        "fcf_reported": -21.13,
        "fcf_ex_sbc": -38.18,
        "buybacks": null,
        "dividends_paid": null,
        "total_cash_and_st_inv": 6.69,
        "accounts_receivable": 0.86,
        "vendor_non_trade_receivables": null,
        "total_debt_incl_lease": 7.16,
        "net_debt": 0.47,
        "total_assets": 152.46,
        "total_equity": 68.75,
        "invested_capital": 69.22,
        "nopat": -38.01
      },
      "scale_usd_b": {
        "revenue": 0.085,
        "operating_income": -0.048,
        "net_income": -0.051,
        "ocf": -0.014,
        "fcf_reported": -0.021,
        "fcf_ex_sbc": -0.038,
        "net_debt": 0.0
      },
      "margins_and_quality_pct": {
        "gross_margin_pct": 51.51,
        "operating_margin_pct": -56.5,
        "net_margin_pct": -60.36,
        "rd_pct_of_rev": 38.88,
        "sga_pct_of_rev": 27.56,
        "effective_tax_rate_pct": 21.0,
        "fcf_reported_margin_pct": -24.81,
        "fcf_ex_sbc_margin_pct": -44.83,
        "sbc_pct_of_rev": 20.02,
        "sbc_pct_of_ocf": -123.71,
        "sbc_ocf_red_flag": false,
        "fcf_ex_sbc_conversion_pct": null,
        "gross_profitability_novy_marx_pct": 28.77,
        "roic_pct": -54.91,
        "goodwill_intang_pct_assets": 0.0
      },
      "leverage_and_efficiency": {
        "current_ratio": 1.32,
        "net_debt_to_ebitda": null,
        "interest_coverage_x": -11.22,
        "capex_to_da_x": 0.36,
        "negative_equity_flag": false,
        "dso_days": 3.7,
        "total_receivables_days": null,
        "dio_days": null,
        "dpo_days": 29.0,
        "cash_conversion_cycle_days": -25.3,
        "diluted_shares_m": 31.66
      }
    },
    {
      "period_id": "Year T-2",
      "scale_usd_m": {
        "revenue": 102.02,
        "gross_profit": 49.86,
        "operating_income": -57.91,
        "ebitda": -32.99,
        "net_income": -59.71,
        "ocf": -7.35,
        "capex": 5.51,
        "sbc": 25.18,
        "fcf_reported": -12.86,
        "fcf_ex_sbc": -38.04,
        "buybacks": 0.0,
        "dividends_paid": null,
        "total_cash_and_st_inv": 12.5,
        "accounts_receivable": 0.8,
        "vendor_non_trade_receivables": null,
        "total_debt_incl_lease": 10.03,
        "net_debt": -2.47,
        "total_assets": 131.69,
        "total_equity": 44.94,
        "invested_capital": 42.47,
        "nopat": -45.74
      },
      "scale_usd_b": {
        "revenue": 0.102,
        "operating_income": -0.058,
        "net_income": -0.06,
        "ocf": -0.007,
        "fcf_reported": -0.013,
        "fcf_ex_sbc": -0.038,
        "net_debt": -0.002
      },
      "margins_and_quality_pct": {
        "gross_margin_pct": 48.87,
        "operating_margin_pct": -56.76,
        "net_margin_pct": -58.53,
        "rd_pct_of_rev": 38.74,
        "sga_pct_of_rev": 26.43,
        "effective_tax_rate_pct": 21.0,
        "fcf_reported_margin_pct": -12.61,
        "fcf_ex_sbc_margin_pct": -37.29,
        "sbc_pct_of_rev": 24.68,
        "sbc_pct_of_ocf": -342.54,
        "sbc_ocf_red_flag": false,
        "fcf_ex_sbc_conversion_pct": null,
        "gross_profitability_novy_marx_pct": 37.86,
        "roic_pct": -107.72,
        "goodwill_intang_pct_assets": 0.0
      },
      "leverage_and_efficiency": {
        "current_ratio": 0.67,
        "net_debt_to_ebitda": null,
        "interest_coverage_x": -15.27,
        "capex_to_da_x": 0.22,
        "negative_equity_flag": false,
        "dso_days": 2.9,
        "total_receivables_days": null,
        "dio_days": null,
        "dpo_days": 13.8,
        "cash_conversion_cycle_days": -10.9,
        "diluted_shares_m": 36.01
      }
    },
    {
      "period_id": "Year T-1",
      "scale_usd_m": {
        "revenue": 127.63,
        "gross_profit": 69.34,
        "operating_income": -46.29,
        "ebitda": -17.96,
        "net_income": -48.53,
        "ocf": 12.51,
        "capex": 1.71,
        "sbc": 28.63,
        "fcf_reported": 10.79,
        "fcf_ex_sbc": -17.83,
        "buybacks": 0.0,
        "dividends_paid": null,
        "total_cash_and_st_inv": 54.91,
        "accounts_receivable": 1.83,
        "vendor_non_trade_receivables": null,
        "total_debt_incl_lease": 16.87,
        "net_debt": -38.05,
        "total_assets": 168.56,
        "total_equity": 77.62,
        "invested_capital": 39.58,
        "nopat": -36.57
      },
      "scale_usd_b": {
        "revenue": 0.128,
        "operating_income": -0.046,
        "net_income": -0.049,
        "ocf": 0.013,
        "fcf_reported": 0.011,
        "fcf_ex_sbc": -0.018,
        "net_debt": -0.038
      },
      "margins_and_quality_pct": {
        "gross_margin_pct": 54.33,
        "operating_margin_pct": -36.27,
        "net_margin_pct": -38.03,
        "rd_pct_of_rev": 32.98,
        "sga_pct_of_rev": 22.8,
        "effective_tax_rate_pct": 21.0,
        "fcf_reported_margin_pct": 8.46,
        "fcf_ex_sbc_margin_pct": -13.97,
        "sbc_pct_of_rev": 22.43,
        "sbc_pct_of_ocf": 228.93,
        "sbc_ocf_red_flag": true,
        "fcf_ex_sbc_conversion_pct": null,
        "gross_profitability_novy_marx_pct": 41.14,
        "roic_pct": -92.4,
        "goodwill_intang_pct_assets": 0.0
      },
      "leverage_and_efficiency": {
        "current_ratio": 1.1,
        "net_debt_to_ebitda": null,
        "interest_coverage_x": null,
        "capex_to_da_x": 0.06,
        "negative_equity_flag": false,
        "dso_days": 5.2,
        "total_receivables_days": null,
        "dio_days": null,
        "dpo_days": 9.1,
        "cash_conversion_cycle_days": -3.9,
        "diluted_shares_m": 43.54
      }
    },
    {
      "period_id": "Year T",
      "scale_usd_m": {
        "revenue": 145.84,
        "gross_profit": 88.79,
        "operating_income": -23.62,
        "ebitda": 1.97,
        "net_income": -25.61,
        "ocf": 23.54,
        "capex": 4.69,
        "sbc": 26.44,
        "fcf_reported": 18.85,
        "fcf_ex_sbc": -7.59,
        "buybacks": 1.98,
        "dividends_paid": null,
        "total_cash_and_st_inv": 51.38,
        "accounts_receivable": 3.48,
        "vendor_non_trade_receivables": null,
        "total_debt_incl_lease": 25.42,
        "net_debt": -25.96,
        "total_assets": 191.83,
        "total_equity": 83.22,
        "invested_capital": 57.26,
        "nopat": -18.66
      },
      "scale_usd_b": {
        "revenue": 0.146,
        "operating_income": -0.024,
        "net_income": -0.026,
        "ocf": 0.024,
        "fcf_reported": 0.019,
        "fcf_ex_sbc": -0.008,
        "net_debt": -0.026
      },
      "margins_and_quality_pct": {
        "gross_margin_pct": 60.89,
        "operating_margin_pct": -16.2,
        "net_margin_pct": -17.56,
        "rd_pct_of_rev": 31.62,
        "sga_pct_of_rev": 19.82,
        "effective_tax_rate_pct": 21.0,
        "fcf_reported_margin_pct": 12.93,
        "fcf_ex_sbc_margin_pct": -5.2,
        "sbc_pct_of_rev": 18.13,
        "sbc_pct_of_ocf": 112.28,
        "sbc_ocf_red_flag": true,
        "fcf_ex_sbc_conversion_pct": null,
        "gross_profitability_novy_marx_pct": 46.29,
        "roic_pct": -32.59,
        "goodwill_intang_pct_assets": 0.0
      },
      "leverage_and_efficiency": {
        "current_ratio": 1.07,
        "net_debt_to_ebitda": -13.19,
        "interest_coverage_x": null,
        "capex_to_da_x": 0.18,
        "negative_equity_flag": false,
        "dso_days": 8.7,
        "total_receivables_days": null,
        "dio_days": null,
        "dpo_days": 10.2,
        "cash_conversion_cycle_days": -1.5,
        "diluted_shares_m": 56.21
      }
    }
  ]
}
```
