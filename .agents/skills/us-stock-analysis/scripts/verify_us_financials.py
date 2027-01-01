#!/usr/bin/env python3
"""
Deterministic US GAAP Financial Verification & Empirically Validated Quant Engine
Zero mental math: computes accounting identities, FCF-minus-SBC, Piotroski F-Score,
Beneish M-Score, Sloan Accruals, ROIC vs. WACC, ROIIC, Reverse DCF implied growth,
and deterministic Peer EV/EBIT, FCF Yield, and Peer Percentile Rankings.

Usage:
  python3 scripts/verify_us_financials.py \
      --input workspace/AAPL/raw_edgar.json \
      --market workspace/AAPL/market_context.json \
      --output workspace/AAPL/verified_metrics.json
"""

import argparse
import json
import statistics
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

_SCRIPT_DIR = Path(__file__).resolve().parent
if str(_SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPT_DIR))

import data_guard

MILLION = 1e6
BILLION = 1e9
DEFAULT_ERP = 0.05          # 5.0% Equity Risk Premium
DEFAULT_TERMINAL_G = 0.025  # 2.5% perpetual growth


def safe_div(num: Optional[float], den: Optional[float]) -> Optional[float]:
    if num is None or den is None or abs(den) < 1e-9:
        return None
    return num / den


def pct(val: Optional[float]) -> Optional[float]:
    return round(val * 100.0, 2) if val is not None else None


def pct_chg(curr: Optional[float], prev: Optional[float]) -> Optional[float]:
    if curr is None or prev is None or abs(prev) < 1e-9:
        return None
    return round((curr / prev - 1.0) * 100.0, 2)


def to_m(val: Optional[float]) -> Optional[float]:
    return round(val / MILLION, 2) if val is not None else None


def to_b(val: Optional[float]) -> Optional[float]:
    return round(val / BILLION, 3) if val is not None else None


def g(d: Dict[str, Any], key: str, default: Optional[float] = None) -> Optional[float]:
    v = d.get(key, default)
    return float(v) if v is not None else default


def check_identities(p: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Verify deterministic US GAAP accounting identities."""
    mult = float(p.get("unit_multiplier", 1.0))
    bs = p.get("balance_sheet", {})
    cf = p.get("cash_flow", {})
    ta = g(bs, "total_assets")
    tol = max(1e6, (abs(ta) * 0.001) if ta else 1e6, mult * 2.0)

    checks: List[Dict[str, Any]] = []
    tl = g(bs, "total_liabilities")
    te = g(bs, "total_equity")
    if None not in (ta, tl, te):
        diff = ta - (tl + te)
        checks.append({
            "check": "Balance Sheet Identity (Assets == Liabilities + Equity)",
            "diff_usd": round(diff, 2),
            "tolerance_usd": round(tol, 2),
            "status": "PASS" if abs(diff) <= tol else "FAIL",
        })

    ocf = g(cf, "ocf")
    icf = g(cf, "icf")
    fcf_fin = g(cf, "fcf_financing")
    fx = g(cf, "fx_effect_on_cash", 0.0) or 0.0
    beg_cash = g(cf, "beginning_cash")
    end_cash = g(cf, "ending_cash")
    if None not in (ocf, icf, fcf_fin, beg_cash, end_cash):
        diff = (ocf + icf + fcf_fin + fx) - (end_cash - beg_cash)
        checks.append({
            "check": "Cash Flow Reconciliation (OCF + ICF + Financing + FX == Delta Cash)",
            "diff_usd": round(diff, 2),
            "tolerance_usd": round(tol, 2),
            "status": "PASS" if abs(diff) <= tol else "FAIL",
        })

    return checks


def compute_period_metrics(p: Dict[str, Any]) -> Dict[str, Any]:
    inc = p.get("income_statement", {})
    bs = p.get("balance_sheet", {})
    cf = p.get("cash_flow", {})

    rev = g(inc, "revenue")
    cogs = g(inc, "cost_of_revenue")
    gp = g(inc, "gross_profit")
    if gp is None and rev is not None and cogs is not None:
        gp = rev - cogs
    rd = g(inc, "rd_expense")
    sga = g(inc, "sga_expense")
    ebit = g(inc, "operating_income")
    interest = abs(g(inc, "interest_expense", 0.0) or 0.0)
    pretax = g(inc, "pretax_income")
    tax = g(inc, "tax_expense")
    ni = g(inc, "net_income")
    shares = g(inc, "diluted_shares")

    ocf = g(cf, "ocf")
    capex = abs(g(cf, "capex", 0.0) or 0.0) if g(cf, "capex") is not None else None
    da = abs(g(cf, "depreciation_amortization", 0.0) or 0.0) if g(cf, "depreciation_amortization") is not None else None
    sbc = abs(g(cf, "sbc", 0.0) or 0.0) if g(cf, "sbc") is not None else 0.0
    buybacks = abs(g(cf, "buybacks", 0.0) or 0.0) if g(cf, "buybacks") is not None else None
    dividends = abs(g(cf, "dividends_paid", 0.0) or 0.0) if g(cf, "dividends_paid") is not None else None

    ebitda = (ebit + da) if (ebit is not None and da is not None) else None
    fcf_reported = (ocf - capex) if (ocf is not None and capex is not None) else None
    fcf_ex_sbc = (fcf_reported - sbc) if (fcf_reported is not None) else None

    cash = g(bs, "cash_and_equivalents", 0.0) or 0.0
    st_inv = g(bs, "short_term_investments", 0.0) or 0.0
    total_cash = cash + st_inv
    ar = g(bs, "accounts_receivable")
    vendor_ar = g(bs, "vendor_non_trade_receivables")
    inv = g(bs, "inventory")
    ca = g(bs, "current_assets")
    ppe = g(bs, "ppe_net")
    gw = g(bs, "goodwill", 0.0) or 0.0
    intang = g(bs, "intangible_assets", 0.0) or 0.0
    ta = g(bs, "total_assets")
    ap = g(bs, "accounts_payable")
    cl = g(bs, "current_liabilities")
    st_debt = g(bs, "short_term_debt", 0.0) or 0.0
    lt_debt = g(bs, "long_term_debt", 0.0) or 0.0
    lease_cur = g(bs, "operating_lease_liability_current", 0.0) or 0.0
    lease_nc = g(bs, "operating_lease_liability_noncurrent", 0.0) or 0.0
    tl = g(bs, "total_liabilities")
    te = g(bs, "total_equity")

    total_debt_excl_lease = st_debt + lt_debt
    total_debt_incl_lease = total_debt_excl_lease + lease_cur + lease_nc
    net_debt = total_debt_incl_lease - total_cash

    # Effective tax rate bounded to [0%, 40%] for NOPAT stability
    raw_etr = safe_div(tax, pretax) if (tax is not None and pretax and pretax > 0) else 0.21
    eff_tax_rate = min(max(raw_etr if raw_etr is not None else 0.21, 0.0), 0.40)
    nopat = (ebit * (1.0 - eff_tax_rate)) if ebit is not None else None

    # Invested Capital = Total Debt (incl. leases) + Total Equity - Cash & ST Investments
    invested_capital = (total_debt_incl_lease + te - total_cash) if te is not None else None
    roic = safe_div(nopat, invested_capital) if (nopat is not None and invested_capital and invested_capital > 0) else None

    # Working capital efficiency (trade AR strictly separated from vendor non-trade receivables)
    dso = round(safe_div(ar, rev) * 365.0, 1) if (ar is not None and rev) else None
    total_ar = (ar or 0.0) + vendor_ar if (ar is not None and vendor_ar is not None) else None
    total_rec_days = round(safe_div(total_ar, rev) * 365.0, 1) if (total_ar is not None and rev) else None
    dio = round(safe_div(inv, cogs) * 365.0, 1) if (inv is not None and cogs) else None
    dpo = round(safe_div(ap, cogs) * 365.0, 1) if (ap is not None and cogs) else None
    ccc = round((dso or 0.0) + (dio or 0.0) - (dpo or 0.0), 1) if dso is not None else None

    return {
        "period_id": p.get("period_id"),
        "period_end": p.get("period_end"),
        "filing_date": p.get("filing_date"),
        "scale_usd_m": {
            "revenue": to_m(rev),
            "gross_profit": to_m(gp),
            "operating_income": to_m(ebit),
            "ebitda": to_m(ebitda),
            "net_income": to_m(ni),
            "ocf": to_m(ocf),
            "capex": to_m(capex),
            "sbc": to_m(sbc),
            "fcf_reported": to_m(fcf_reported),
            "fcf_ex_sbc": to_m(fcf_ex_sbc),
            "buybacks": to_m(buybacks),
            "dividends_paid": to_m(dividends),
            "total_cash_and_st_inv": to_m(total_cash),
            "accounts_receivable": to_m(ar),
            "vendor_non_trade_receivables": to_m(vendor_ar),
            "total_debt_incl_lease": to_m(total_debt_incl_lease),
            "net_debt": to_m(net_debt),
            "total_assets": to_m(ta),
            "total_equity": to_m(te),
            "invested_capital": to_m(invested_capital),
            "nopat": to_m(nopat),
        },
        "scale_usd_b": {
            "revenue": to_b(rev),
            "operating_income": to_b(ebit),
            "net_income": to_b(ni),
            "ocf": to_b(ocf),
            "fcf_reported": to_b(fcf_reported),
            "fcf_ex_sbc": to_b(fcf_ex_sbc),
            "net_debt": to_b(net_debt),
        },
        "margins_and_quality_pct": {
            "gross_margin_pct": pct(safe_div(gp, rev)),
            "operating_margin_pct": pct(safe_div(ebit, rev)),
            "net_margin_pct": pct(safe_div(ni, rev)),
            "rd_pct_of_rev": pct(safe_div(rd, rev)),
            "sga_pct_of_rev": pct(safe_div(sga, rev)),
            "effective_tax_rate_pct": pct(eff_tax_rate),
            "fcf_reported_margin_pct": pct(safe_div(fcf_reported, rev)),
            "fcf_ex_sbc_margin_pct": pct(safe_div(fcf_ex_sbc, rev)),
            "sbc_pct_of_rev": pct(safe_div(sbc, rev)),
            "sbc_pct_of_ocf": pct(safe_div(sbc, ocf)),
            "sbc_ocf_red_flag": bool(ocf and ocf > 0 and (sbc / ocf) > 0.15),
            "fcf_ex_sbc_conversion_pct": pct(safe_div(fcf_ex_sbc, ni)) if (ni and ni > 0) else None,
            "gross_profitability_novy_marx_pct": pct(safe_div(gp, ta)),
            "roic_pct": pct(roic),
            "goodwill_intang_pct_assets": pct(safe_div(gw + intang, ta)),
        },
        "leverage_and_efficiency": {
            "current_ratio": round(safe_div(ca, cl), 2) if safe_div(ca, cl) is not None else None,
            "net_debt_to_ebitda": round(safe_div(net_debt, ebitda), 2) if (ebitda and ebitda > 0) else None,
            "interest_coverage_x": round(safe_div(ebit, interest), 2) if (ebit is not None and interest > 0) else None,
            "capex_to_da_x": round(safe_div(capex, da), 2) if (capex is not None and da and da > 0) else None,
            "negative_equity_flag": bool(te is not None and te < 0),
            "dso_days": dso,
            "total_receivables_days": total_rec_days,
            "dio_days": dio,
            "dpo_days": dpo,
            "cash_conversion_cycle_days": ccc,
            "diluted_shares_m": to_m(shares),
        },
        "_raw": {
            "rev": rev, "gp": gp, "ebit": ebit, "ebitda": ebitda, "ni": ni,
            "ocf": ocf, "fcf_reported": fcf_reported, "fcf_ex_sbc": fcf_ex_sbc,
            "capex": capex, "da": da, "sbc": sbc, "sga": sga,
            "ar": ar, "vendor_ar": vendor_ar, "ca": ca, "ppe": ppe, "ta": ta, "cl": cl,
            "lt_debt": lt_debt, "tl": tl, "te": te, "total_debt": total_debt_incl_lease,
            "net_debt": net_debt, "shares": shares, "nopat": nopat,
            "invested_capital": invested_capital, "eff_tax_rate": eff_tax_rate,
            "interest": interest,
        },
    }


def compute_piotroski_f_score(curr: Dict[str, Any], prev: Dict[str, Any]) -> Dict[str, Any]:
    """Compute exact 9-point Piotroski F-Score comparing current FY vs prior FY."""
    c, p = curr["_raw"], prev["_raw"]
    signals: Dict[str, Optional[int]] = {}

    roa_c = safe_div(c["ni"], c["ta"])
    roa_p = safe_div(p["ni"], p["ta"])
    signals["F1_positive_roa"] = 1 if (roa_c is not None and roa_c > 0) else 0
    signals["F2_positive_ocf"] = 1 if (c["ocf"] is not None and c["ocf"] > 0) else 0
    signals["F3_roa_improving"] = 1 if (roa_c is not None and roa_p is not None and roa_c > roa_p) else 0
    signals["F4_accrual_quality_ocf_gt_ni"] = 1 if (c["ocf"] is not None and c["ni"] is not None and c["ocf"] > c["ni"]) else 0

    lev_c = safe_div(c["lt_debt"], c["ta"])
    lev_p = safe_div(p["lt_debt"], p["ta"])
    signals["F5_lower_leverage"] = 1 if (lev_c is not None and lev_p is not None and lev_c <= lev_p) else 0

    cr_c = safe_div(c["ca"], c["cl"])
    cr_p = safe_div(p["ca"], p["cl"])
    signals["F6_higher_current_ratio"] = 1 if (cr_c is not None and cr_p is not None and cr_c > cr_p) else 0

    signals["F7_no_share_dilution"] = 1 if (c["shares"] is not None and p["shares"] is not None and c["shares"] <= p["shares"] * 1.005) else 0

    gm_c = safe_div(c["gp"], c["rev"])
    gm_p = safe_div(p["gp"], p["rev"])
    signals["F8_higher_gross_margin"] = 1 if (gm_c is not None and gm_p is not None and gm_c > gm_p) else 0

    at_c = safe_div(c["rev"], c["ta"])
    at_p = safe_div(p["rev"], p["ta"])
    signals["F9_higher_asset_turnover"] = 1 if (at_c is not None and at_p is not None and at_c > at_p) else 0

    total = sum(v for v in signals.values() if v is not None)
    band = "Strong (7-9)" if total >= 7 else ("Neutral (4-6)" if total >= 4 else "Weak (0-3)")
    return {"score": total, "max_score": 9, "band": band, "signals": signals}


def compute_beneish_m_score(curr: Dict[str, Any], prev: Dict[str, Any]) -> Dict[str, Any]:
    """Compute 8-variable Beneish M-Score (> -1.78 flags elevated manipulation risk)."""
    c, p = curr["_raw"], prev["_raw"]
    try:
        dsri = safe_div(safe_div(c["ar"], c["rev"]), safe_div(p["ar"], p["rev"])) or 1.0
        gmi = safe_div(safe_div(p["gp"], p["rev"]), safe_div(c["gp"], c["rev"])) or 1.0

        aq_c = 1.0 - safe_div((c["ca"] or 0.0) + (c["ppe"] or 0.0), c["ta"]) if c["ta"] else 0.0
        aq_p = 1.0 - safe_div((p["ca"] or 0.0) + (p["ppe"] or 0.0), p["ta"]) if p["ta"] else 0.0
        aqi = safe_div(aq_c, aq_p) if (aq_p and abs(aq_p) > 1e-6) else 1.0

        sgi = safe_div(c["rev"], p["rev"]) or 1.0

        dep_c = safe_div(c["da"], (c["da"] or 0.0) + (c["ppe"] or 0.0)) if (c["da"] is not None and c["ppe"] is not None) else None
        dep_p = safe_div(p["da"], (p["da"] or 0.0) + (p["ppe"] or 0.0)) if (p["da"] is not None and p["ppe"] is not None) else None
        depi = safe_div(dep_p, dep_c) if (dep_c and dep_p) else 1.0

        sgai = safe_div(safe_div(c["sga"], c["rev"]), safe_div(p["sga"], p["rev"])) if (c["sga"] and p["sga"]) else 1.0
        lvgi = safe_div(safe_div(c["tl"], c["ta"]), safe_div(p["tl"], p["ta"])) or 1.0
        tata = safe_div((c["ni"] - c["ocf"]), c["ta"]) if (c["ni"] is not None and c["ocf"] is not None and c["ta"]) else 0.0

        m_score = (
            -4.84
            + 0.920 * dsri
            + 0.528 * gmi
            + 0.404 * aqi
            + 0.892 * sgi
            + 0.115 * depi
            - 0.172 * sgai
            + 4.679 * tata
            - 0.327 * lvgi
        )
        return {
            "m_score": round(m_score, 3),
            "threshold": -1.78,
            "flag": "ELEVATED_RISK" if m_score > -1.78 else "NORMAL",
            "components": {
                "DSRI": round(dsri, 3), "GMI": round(gmi, 3), "AQI": round(aqi, 3),
                "SGI": round(sgi, 3), "DEPI": round(depi, 3), "SGAI": round(sgai, 3),
                "LVGI": round(lvgi, 3), "TATA": round(tata, 4),
            },
        }
    except Exception as exc:
        return {"m_score": None, "error": str(exc)}


def solve_reverse_dcf_growth(
    ev: float, base_fcf: float, wacc: float, terminal_g: float = DEFAULT_TERMINAL_G, years: int = 5
) -> Optional[float]:
    """Solve for implied 5-year FCF CAGR that equates DCF PV to current Enterprise Value."""
    if ev <= 0 or base_fcf <= 0 or wacc <= terminal_g + 0.005:
        return None

    def pv(growth: float) -> float:
        total = 0.0
        fcf = base_fcf
        for t in range(1, years + 1):
            fcf = fcf * (1.0 + growth)
            total += fcf / ((1.0 + wacc) ** t)
        tv = (fcf * (1.0 + terminal_g)) / (wacc - terminal_g)
        total += tv / ((1.0 + wacc) ** years)
        return total

    lo, hi = -0.30, 0.80
    if pv(lo) > ev or pv(hi) < ev:
        return None
    for _ in range(60):
        mid = (lo + hi) / 2.0
        if pv(mid) < ev:
            lo = mid
        else:
            hi = mid
    return round(((lo + hi) / 2.0) * 100.0, 2)


def compute_valuation_and_wacc(latest: Dict[str, Any], market: Dict[str, Any]) -> Dict[str, Any]:
    raw = latest["_raw"]
    tgt = market.get("target", {})
    macro = market.get("macro", {})

    rf = float(macro.get("risk_free_rate") or 0.0425)
    beta = float(tgt.get("beta") or 1.0)
    beta_clamped = min(max(beta, 0.5), 2.5)
    mcap = tgt.get("market_cap")
    ev = tgt.get("enterprise_value")
    if ev is None and mcap is not None and raw["net_debt"] is not None:
        ev = mcap + raw["net_debt"]

    cost_of_equity = rf + beta_clamped * DEFAULT_ERP
    debt = raw["total_debt"] or 0.0
    pretax_kd = safe_div(raw["interest"], debt) if (raw["interest"] and debt > 0) else (rf + 0.015)
    pretax_kd = min(max(pretax_kd or (rf + 0.015), rf), 0.12)
    after_tax_kd = pretax_kd * (1.0 - raw["eff_tax_rate"])

    if mcap and (mcap + debt) > 0:
        w_e = mcap / (mcap + debt)
        w_d = debt / (mcap + debt)
        wacc = w_e * cost_of_equity + w_d * after_tax_kd
    else:
        wacc = cost_of_equity

    roic_pct = latest["margins_and_quality_pct"].get("roic_pct")
    wacc_pct = round(wacc * 100.0, 2)
    roic_wacc_spread = round(roic_pct - wacc_pct, 2) if roic_pct is not None else None

    fcf_rep = raw["fcf_reported"]
    fcf_true = raw["fcf_ex_sbc"]

    return {
        "price_usd": tgt.get("price"),
        "market_cap_usd_b": to_b(mcap),
        "enterprise_value_usd_b": to_b(ev),
        "risk_free_rate_10y_pct": round(rf * 100.0, 2),
        "risk_free_rate_source": macro.get("source"),
        "beta_used": round(beta_clamped, 2),
        "cost_of_equity_pct": round(cost_of_equity * 100.0, 2),
        "after_tax_cost_of_debt_pct": round(after_tax_kd * 100.0, 2),
        "wacc_pct": wacc_pct,
        "roic_minus_wacc_spread_pp": roic_wacc_spread,
        "multiples": {
            "ev_to_ebit_x": round(safe_div(ev, raw["ebit"]), 2) if (ev and raw["ebit"] and raw["ebit"] > 0) else None,
            "ev_to_ebitda_x": round(safe_div(ev, raw["ebitda"]), 2) if (ev and raw["ebitda"] and raw["ebitda"] > 0) else None,
            "ev_to_fcf_reported_x": round(safe_div(ev, fcf_rep), 2) if (ev and fcf_rep and fcf_rep > 0) else None,
            "ev_to_fcf_ex_sbc_x": round(safe_div(ev, fcf_true), 2) if (ev and fcf_true and fcf_true > 0) else None,
            "fcf_reported_yield_pct": pct(safe_div(fcf_rep, mcap)) if (mcap and fcf_rep is not None) else None,
            "fcf_ex_sbc_yield_pct": pct(safe_div(fcf_true, mcap)) if (mcap and fcf_true is not None) else None,
            "fcf_ex_sbc_yield_vs_10y_pp": round(pct(safe_div(fcf_true, mcap)) - round(rf * 100.0, 2), 2)
            if (mcap and fcf_true is not None) else None,
        },
        "reverse_dcf": {
            "horizon_years": 5,
            "terminal_growth_pct": round(DEFAULT_TERMINAL_G * 100.0, 2),
            "implied_5y_cagr_reported_fcf_pct": solve_reverse_dcf_growth(ev, fcf_rep, wacc) if (ev and fcf_rep) else None,
            "implied_5y_cagr_fcf_ex_sbc_pct": solve_reverse_dcf_growth(ev, fcf_true, wacc) if (ev and fcf_true) else None,
        },
    }


def _percentile_rank(target_val: float, universe: List[float]) -> float:
    """Midpoint percentile rank (0-100) of target_val within universe (higher value = higher percentile)."""
    n = len(universe)
    if n == 0:
        return 0.0
    below = sum(1 for x in universe if x < target_val)
    equal = sum(1 for x in universe if x == target_val)
    return round(((below + 0.5 * equal) / n) * 100.0, 1)


def compute_peer_comparison(
    latest: Dict[str, Any], valuation: Dict[str, Any], market: Dict[str, Any]
) -> Optional[Dict[str, Any]]:
    """
    Deterministically compute Peer EV/EBIT, Peer FCF Yield, Peer Medians,
    Target Premium/Discount vs. Peer Median, and exact Target Percentile Rankings.
    """
    peers = market.get("peers") or []
    if not peers:
        return None

    tgt = market.get("target") or {}
    mults = valuation.get("multiples") or {}
    margins = latest.get("margins_and_quality_pct") or {}

    peer_rows: List[Dict[str, Any]] = []
    for p in peers:
        p_mcap = g(p, "market_cap")
        p_ev = g(p, "enterprise_value")
        p_ebit = g(p, "ebit_ttm")
        p_fcf = g(p, "free_cash_flow_ttm")
        p_ev_ebit = g(p, "ev_to_ebit")
        if p_ev_ebit is None and p_ev and p_ebit and p_ebit > 0:
            p_ev_ebit = round(p_ev / p_ebit, 2)
        p_fcf_yield = g(p, "fcf_yield_pct")
        if p_fcf_yield is None and p_fcf is not None and p_mcap and p_mcap > 0:
            p_fcf_yield = round((p_fcf / p_mcap) * 100.0, 2)

        peer_rows.append({
            "ticker": p.get("ticker"),
            "short_name": p.get("short_name"),
            "market_cap_usd_b": to_b(p_mcap),
            "ev_to_ebit_x": round(p_ev_ebit, 2) if p_ev_ebit is not None else None,
            "ev_to_ebitda_x": round(g(p, "ev_to_ebitda"), 2) if g(p, "ev_to_ebitda") is not None else None,
            "trailing_pe": round(g(p, "trailing_pe"), 2) if g(p, "trailing_pe") is not None else None,
            "forward_pe": round(g(p, "forward_pe"), 2) if g(p, "forward_pe") is not None else None,
            "fcf_yield_pct": round(p_fcf_yield, 2) if p_fcf_yield is not None else None,
            "operating_margin_pct": g(p, "operating_margin_pct"),
            "revenue_growth_pct": g(p, "revenue_growth_pct"),
        })

    target_vals: Dict[str, Optional[float]] = {
        "ev_to_ebit_x": mults.get("ev_to_ebit_x") if mults.get("ev_to_ebit_x") is not None else g(tgt, "ev_to_ebit"),
        "ev_to_ebitda_x": mults.get("ev_to_ebitda_x") if mults.get("ev_to_ebitda_x") is not None else g(tgt, "ev_to_ebitda"),
        "trailing_pe": round(g(tgt, "trailing_pe"), 2) if g(tgt, "trailing_pe") is not None else None,
        "forward_pe": round(g(tgt, "forward_pe"), 2) if g(tgt, "forward_pe") is not None else None,
        "fcf_yield_pct": mults.get("fcf_reported_yield_pct") if mults.get("fcf_reported_yield_pct") is not None else g(tgt, "fcf_yield_pct"),
        "operating_margin_pct": margins.get("operating_margin_pct") if margins.get("operating_margin_pct") is not None else g(tgt, "operating_margin_pct"),
        "revenue_growth_pct": g(tgt, "revenue_growth_pct"),
    }

    metric_specs = [
        ("ev_to_ebit_x", "lower_is_cheaper", "pct_diff"),
        ("ev_to_ebitda_x", "lower_is_cheaper", "pct_diff"),
        ("trailing_pe", "lower_is_cheaper", "pct_diff"),
        ("forward_pe", "lower_is_cheaper", "pct_diff"),
        ("fcf_yield_pct", "higher_is_cheaper", "pp_diff"),
        ("operating_margin_pct", "higher_is_better", "pp_diff"),
        ("revenue_growth_pct", "higher_is_better", "pp_diff"),
    ]

    summary_stats: Dict[str, Any] = {}
    for key, direction, diff_mode in metric_specs:
        peer_vals = [r[key] for r in peer_rows if r.get(key) is not None]
        t_val = target_vals.get(key)
        if not peer_vals:
            summary_stats[key] = {
                "target": t_val,
                "peer_count": 0,
                "peer_median": None,
                "peer_mean": None,
                "peer_min": None,
                "peer_max": None,
                "target_percentile_rank": None,
                "direction": direction,
            }
            continue

        med = round(statistics.median(peer_vals), 2)
        mean = round(statistics.mean(peer_vals), 2)
        entry: Dict[str, Any] = {
            "target": t_val,
            "peer_count": len(peer_vals),
            "peer_median": med,
            "peer_mean": mean,
            "peer_min": round(min(peer_vals), 2),
            "peer_max": round(max(peer_vals), 2),
            "direction": direction,
        }
        if t_val is not None:
            universe = peer_vals + [t_val]
            entry["target_percentile_rank"] = _percentile_rank(t_val, universe)
            if diff_mode == "pct_diff" and abs(med) > 1e-9:
                entry["vs_peer_median_pct"] = round((t_val / med - 1.0) * 100.0, 2)
            elif diff_mode == "pp_diff":
                entry["vs_peer_median_pp"] = round(t_val - med, 2)
        else:
            entry["target_percentile_rank"] = None

        summary_stats[key] = entry

    return {
        "peer_count": len(peer_rows),
        "peer_tickers": [r["ticker"] for r in peer_rows if r.get("ticker")],
        "metrics": summary_stats,
        "peers": peer_rows,
    }


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Deterministic US GAAP Financial Verifier")
    parser.add_argument("--input", required=True, help="Path to raw_edgar.json")
    parser.add_argument("--market", default=None, help="Optional path to market_context.json")
    parser.add_argument("--output", required=True, help="Path to write verified_metrics.json")
    parser.add_argument("--manifest", default=None, help="Optional path to upstream manifest.json (auto-checked next to --market if present)")
    parser.add_argument("--allow-degraded", action="store_true", help="Allow running with a non-fresh upstream manifest")
    args = parser.parse_args(argv)

    manifest_to_check: Optional[Path] = None
    if args.manifest:
        manifest_to_check = Path(args.manifest)
    elif args.market:
        sibling_manifest = Path(args.market).resolve().parent / "manifest.json"
        if sibling_manifest.exists():
            manifest_to_check = sibling_manifest

    if manifest_to_check is not None:
        ok, manifest_info = data_guard.verify_upstream_manifest(
            manifest_to_check, allow_degraded=args.allow_degraded
        )
        if not ok:
            freshness = manifest_info.get("freshness") if isinstance(manifest_info, dict) else {}
            status = (freshness or {}).get("status") or manifest_info.get("error", "blocked")
            reasons = "; ".join((freshness or {}).get("reasons") or [])
            detail = f"{status}: {reasons}" if reasons else str(status)
            print(
                f"BLOCKED (exit {data_guard.EXIT_DATA_GATE_BLOCKED}): Upstream manifest freshness gate failed "
                f"({manifest_to_check}): {data_guard.redact_secrets(detail)}",
                file=sys.stderr,
            )
            return data_guard.EXIT_DATA_GATE_BLOCKED

    raw_data = json.loads(Path(args.input).read_text(encoding="utf-8"))
    periods = raw_data.get("periods", [])
    if not periods:
        print("ERROR: No periods found in input JSON.", file=sys.stderr)
        return 1

    all_pass = True
    identity_report: Dict[str, List[Dict[str, Any]]] = {}
    computed_periods: List[Dict[str, Any]] = []

    for p in periods:
        pid = p.get("period_id", "UNKNOWN")
        checks = check_identities(p)
        identity_report[pid] = checks
        if any(c["status"] == "FAIL" for c in checks):
            all_pass = False
        computed_periods.append(compute_period_metrics(p))

    yoy_latest: Dict[str, Optional[float]] = {}
    piotroski = None
    beneish = None
    sloan_accruals_pct = None
    roiic_pct = None

    if len(computed_periods) >= 2:
        curr, prev = computed_periods[-1], computed_periods[-2]
        c, p = curr["_raw"], prev["_raw"]
        yoy_latest = {
            "revenue_yoy_pct": pct_chg(c["rev"], p["rev"]),
            "operating_income_yoy_pct": pct_chg(c["ebit"], p["ebit"]),
            "net_income_yoy_pct": pct_chg(c["ni"], p["ni"]),
            "ocf_yoy_pct": pct_chg(c["ocf"], p["ocf"]),
            "fcf_ex_sbc_yoy_pct": pct_chg(c["fcf_ex_sbc"], p["fcf_ex_sbc"]),
            "diluted_shares_yoy_pct": pct_chg(c["shares"], p["shares"]),
        }
        piotroski = compute_piotroski_f_score(curr, prev)
        beneish = compute_beneish_m_score(curr, prev)
        if None not in (c["ni"], c["ocf"], c["ta"], p["ta"]):
            avg_ta = (c["ta"] + p["ta"]) / 2.0
            sloan_accruals_pct = pct(safe_div(c["ni"] - c["ocf"], avg_ta))
        if None not in (c["nopat"], p["nopat"], c["invested_capital"], p["invested_capital"]):
            delta_ic = c["invested_capital"] - p["invested_capital"]
            if abs(delta_ic) > 1e6:
                roiic_pct = pct(safe_div(c["nopat"] - p["nopat"], delta_ic))

    valuation = None
    peer_comparison = None
    if args.market and Path(args.market).exists():
        market_data = json.loads(Path(args.market).read_text(encoding="utf-8"))
        valuation = compute_valuation_and_wacc(computed_periods[-1], market_data)
        peer_comparison = compute_peer_comparison(computed_periods[-1], valuation, market_data)

    clean_periods = [{k: v for k, v in cp.items() if k != "_raw"} for cp in computed_periods]

    result = {
        "meta": raw_data.get("meta", {}),
        "identity_gate": {
            "overall_status": "PASS" if all_pass else "FAIL",
            "by_period": identity_report,
        },
        "latest_yoy_growth": yoy_latest,
        "empirical_scores": {
            "piotroski_f_score": piotroski,
            "beneish_m_score": beneish,
            "sloan_accruals_pct": sloan_accruals_pct,
            "sloan_accruals_flag": "HIGH_ACCRUALS" if (sloan_accruals_pct is not None and sloan_accruals_pct > 5.0) else "NORMAL",
            "roiic_pct": roiic_pct,
        },
        "valuation_and_reverse_dcf": valuation,
        "peer_comparison": peer_comparison,
        "periods": clean_periods,
    }

    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(result, indent=2), encoding="utf-8")

    print(f"Identity Gate: {result['identity_gate']['overall_status']} -> {out_path}")
    if piotroski:
        print(f"  Piotroski F-Score: {piotroski['score']}/9 ({piotroski['band']})")
    if beneish and beneish.get("m_score") is not None:
        print(f"  Beneish M-Score:   {beneish['m_score']} ({beneish['flag']})")
    if valuation and valuation.get("reverse_dcf"):
        print(f"  WACC:              {valuation['wacc_pct']}% | Reverse DCF (FCF-SBC): {valuation['reverse_dcf']['implied_5y_cagr_fcf_ex_sbc_pct']}%")
    if peer_comparison:
        ev_ebit = peer_comparison["metrics"]["ev_to_ebit_x"]
        fcf_y = peer_comparison["metrics"]["fcf_yield_pct"]
        print(
            f"  Peer Percentiles ({peer_comparison['peer_count']} peers): "
            f"EV/EBIT={ev_ebit['target']}x vs med {ev_ebit['peer_median']}x (P{ev_ebit['target_percentile_rank']}), "
            f"FCF Yield={fcf_y['target']}% vs med {fcf_y['peer_median']}% (P{fcf_y['target_percentile_rank']})"
        )

    return 0 if all_pass else 2


if __name__ == "__main__":
    sys.exit(main())
