#!/usr/bin/env python3
"""
Pure-Stdlib Apache Ossie (v0.3.0.dev0) Metric Registry Validator for f43d/agy-usstock.

Zero third-party dependencies (100% Python stdlib):
  1. Parses human-readable block YAML (plus JSON-in-YAML fallback) with duplicate-key detection.
  2. Validates Apache Ossie v0.3.0.dev0 flat semantic-model structure & AGY_CERTIFIED governance metadata.
  3. Verifies exact constant & formula parity between scripts/metrics_registry.yaml and
     scripts/verify_us_financials.py without modifying any proprietary scoring models.

Usage:
  python3 scripts/validate_metrics_registry.py
  python3 scripts/validate_metrics_registry.py --check-fixtures
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

SCRIPT_DIR = Path(__file__).resolve().parent


def _find_repo_root(start: Path) -> Path:
    for p in (start, *start.parents):
        if (p / "tests").is_dir() and (p / "AGENTS.md").is_file():
            return p
    return start.parent


REPO_ROOT = _find_repo_root(SCRIPT_DIR)
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))


# ---------------------------------------------------------------------------
# Pure-Stdlib YAML Subset Parser (Block Mappings, Sequences, Scalars, Comments)
# ---------------------------------------------------------------------------

def _strip_comment(line: str) -> str:
    in_single = False
    in_double = False
    escaped = False
    for idx, ch in enumerate(line):
        if escaped:
            escaped = False
            continue
        if ch == "\\" and in_double:
            escaped = True
            continue
        if ch == "'" and not in_double:
            in_single = not in_single
        elif ch == '"' and not in_single:
            in_double = not in_double
        elif ch == "#" and not in_single and not in_double:
            if idx == 0 or line[idx - 1].isspace():
                return line[:idx].rstrip()
    return line.rstrip()


def _split_top_level(text: str, sep: str = ",") -> List[str]:
    parts: List[str] = []
    buf: List[str] = []
    depth = 0
    in_single = False
    in_double = False
    escaped = False
    for ch in text:
        if escaped:
            buf.append(ch)
            escaped = False
            continue
        if ch == "\\" and in_double:
            buf.append(ch)
            escaped = True
            continue
        if ch == "'" and not in_double:
            in_single = not in_single
        elif ch == '"' and not in_single:
            in_double = not in_double
        elif not in_single and not in_double:
            if ch in "[{":
                depth += 1
            elif ch in "]}":
                depth -= 1
            elif ch == sep and depth == 0:
                parts.append("".join(buf).strip())
                buf = []
                continue
        buf.append(ch)
    tail = "".join(buf).strip()
    if tail:
        parts.append(tail)
    return parts


def _parse_scalar(raw: str) -> Any:
    val = raw.strip()
    if val == "":
        return ""
    if (val.startswith('"') and val.endswith('"')) or (val.startswith("'") and val.endswith("'")):
        if val.startswith('"'):
            return json.loads(val)
        return val[1:-1].replace("''", "'")
    if val.startswith("[") and val.endswith("]"):
        inner = val[1:-1].strip()
        if not inner:
            return []
        return [_parse_scalar(item) for item in _split_top_level(inner, ",")]
    if val.startswith("{") and val.endswith("}"):
        inner = val[1:-1].strip()
        if not inner:
            return {}
        out: Dict[str, Any] = {}
        for item in _split_top_level(inner, ","):
            k, v = _split_key_value(item)
            if k in out:
                raise ValueError(f"Duplicate key in inline mapping: {k}")
            out[k] = _parse_scalar(v)
        return out
    low = val.lower()
    if low in ("null", "~"):
        return None
    if low == "true":
        return True
    if low == "false":
        return False
    try:
        if val.startswith(("0x", "0X")):
            return int(val, 16)
        if "." not in val and "e" not in low:
            return int(val)
        return float(val)
    except ValueError:
        return val


def _split_key_value(text: str) -> Tuple[str, str]:
    in_single = False
    in_double = False
    escaped = False
    for idx, ch in enumerate(text):
        if escaped:
            escaped = False
            continue
        if ch == "\\" and in_double:
            escaped = True
            continue
        if ch == "'" and not in_double:
            in_single = not in_single
        elif ch == '"' and not in_single:
            in_double = not in_double
        elif ch == ":" and not in_single and not in_double:
            if idx + 1 == len(text) or text[idx + 1].isspace():
                key_raw = text[:idx].strip()
                val_raw = text[idx + 1:].strip()
                return str(_parse_scalar(key_raw)), val_raw
    raise ValueError(f"Invalid YAML mapping entry (missing ': '): {text!r}")


def parse_yaml_stdlib(text: str) -> Any:
    stripped = text.lstrip("\ufeff").strip()
    if not stripped:
        return {}
    if stripped.startswith(("{", "[")):
        return json.loads(stripped)

    tokens: List[Tuple[int, str]] = []
    for raw_line in text.lstrip("\ufeff").splitlines():
        cleaned = _strip_comment(raw_line)
        if not cleaned.strip():
            continue
        indent = len(cleaned) - len(cleaned.lstrip(" "))
        if "\t" in cleaned[:indent]:
            raise ValueError(f"Tab indentation not permitted in YAML: {raw_line!r}")
        tokens.append((indent, cleaned[indent:]))

    def parse_block(idx: int, min_indent: int) -> Tuple[Any, int]:
        if idx >= len(tokens):
            return None, idx
        cur_indent, cur_text = tokens[idx]
        if cur_indent < min_indent:
            return None, idx
        if cur_text == "-" or cur_text.startswith("- "):
            return parse_seq(idx, cur_indent)
        return parse_map(idx, cur_indent)

    def parse_seq(idx: int, seq_indent: int) -> Tuple[List[Any], int]:
        items: List[Any] = []
        while idx < len(tokens):
            indent, text_line = tokens[idx]
            if indent < seq_indent:
                break
            if indent != seq_indent or not (text_line == "-" or text_line.startswith("- ")):
                break
            rest = text_line[1:].strip()
            idx += 1
            if not rest:
                val, idx = parse_block(idx, seq_indent + 1)
                items.append(val)
                continue
            has_kv = False
            try:
                k, v = _split_key_value(rest)
                has_kv = True
            except ValueError:
                has_kv = False
            if has_kv:
                entry: Dict[str, Any] = {}
                item_map_indent = seq_indent + 2
                if v == "":
                    child, idx = parse_block(idx, item_map_indent + 1)
                    entry[k] = child
                else:
                    entry[k] = _parse_scalar(v)
                if idx < len(tokens) and tokens[idx][0] >= item_map_indent:
                    sibling_indent = tokens[idx][0]
                    while idx < len(tokens) and tokens[idx][0] == sibling_indent:
                        s_text = tokens[idx][1]
                        if s_text == "-" or s_text.startswith("- "):
                            break
                        sk, sv = _split_key_value(s_text)
                        if sk in entry:
                            raise ValueError(f"Duplicate YAML key: {sk}")
                        idx += 1
                        if sv == "":
                            child, idx = parse_block(idx, sibling_indent + 1)
                            entry[sk] = child
                        else:
                            entry[sk] = _parse_scalar(sv)
                items.append(entry)
            else:
                items.append(_parse_scalar(rest))
        return items, idx

    def parse_map(idx: int, map_indent: int) -> Tuple[Dict[str, Any], int]:
        mapping: Dict[str, Any] = {}
        while idx < len(tokens):
            indent, text_line = tokens[idx]
            if indent < map_indent:
                break
            if indent != map_indent:
                raise ValueError(f"Unexpected indentation ({indent} vs {map_indent}): {text_line!r}")
            if text_line == "-" or text_line.startswith("- "):
                break
            k, v = _split_key_value(text_line)
            if k in mapping:
                raise ValueError(f"Duplicate YAML key: {k}")
            idx += 1
            if v == "":
                child, idx = parse_block(idx, map_indent + 1)
                mapping[k] = child
            else:
                mapping[k] = _parse_scalar(v)
        return mapping, idx

    result, next_idx = parse_block(0, 0)
    if next_idx != len(tokens):
        raise ValueError(f"Unconsumed trailing YAML content at token {next_idx}: {tokens[next_idx]!r}")
    return result


def load_registry(path: Path) -> Dict[str, Any]:
    data = parse_yaml_stdlib(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("Registry root must be a YAML mapping")
    return data


# ---------------------------------------------------------------------------
# Apache Ossie v0.3.0.dev0 Structural & Governance Validator
# ---------------------------------------------------------------------------

def get_agy_extension(metric: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    for ext in metric.get("custom_extensions") or []:
        if isinstance(ext, dict) and ext.get("vendor_name") == "AGY_CERTIFIED":
            data = ext.get("data")
            if isinstance(data, dict):
                return data
    return None


def validate_ossie_structure(registry: Dict[str, Any], expected_min_metrics: int = 12) -> List[str]:
    errors: List[str] = []
    if "semantic_model" in registry:
        errors.append("Legacy 'semantic_model' wrapper found; Apache Ossie v0.3.0.dev0 requires flat root keys.")
    for key in ("version", "name", "description", "datasets", "metrics", "ai_context"):
        if key not in registry or registry[key] is None:
            errors.append(f"Missing required Apache Ossie root key: '{key}'")

    version = str(registry.get("version") or "")
    if not version.startswith("0.3."):
        errors.append(f"Expected Apache Ossie 0.3.x version, got '{version}'")

    datasets = registry.get("datasets") or []
    if not isinstance(datasets, list) or not datasets:
        errors.append("'datasets' must be a non-empty list")
    else:
        ds_names = set()
        for ds in datasets:
            ds_name = ds.get("name")
            if not ds_name:
                errors.append("Dataset missing 'name'")
            elif ds_name in ds_names:
                errors.append(f"Duplicate dataset name: '{ds_name}'")
            ds_names.add(ds_name)
            if not ds.get("source"):
                errors.append(f"Dataset '{ds_name}' missing 'source'")
            fields = ds.get("fields") or []
            if not isinstance(fields, list) or not fields:
                errors.append(f"Dataset '{ds_name}' must declare at least one field")

    metrics = registry.get("metrics") or []
    if not isinstance(metrics, list) or len(metrics) < expected_min_metrics:
        errors.append(f"Expected at least {expected_min_metrics} certified metrics, found {len(metrics) if isinstance(metrics, list) else 0}")
    else:
        m_names = set()
        for m in metrics:
            mn = m.get("name")
            if not mn:
                errors.append("Metric missing 'name'")
                continue
            if mn in m_names:
                errors.append(f"Duplicate metric name: '{mn}'")
            m_names.add(mn)
            if not m.get("description"):
                errors.append(f"Metric '{mn}' missing 'description'")
            dialects = (m.get("expression") or {}).get("dialects") or []
            dialect_names = {d.get("dialect") for d in dialects if isinstance(d, dict) and d.get("expression")}
            if "ANSI_SQL" not in dialect_names or "PYTHON_STDLIB" not in dialect_names:
                errors.append(f"Metric '{mn}' must define both ANSI_SQL and PYTHON_STDLIB expression dialects")
            if not isinstance(m.get("ai_context"), dict) or not m["ai_context"].get("instructions"):
                errors.append(f"Metric '{mn}' missing structured 'ai_context.instructions'")
            ext = get_agy_extension(m)
            if ext is None:
                errors.append(f"Metric '{mn}' missing AGY_CERTIFIED custom_extension")
            else:
                if ext.get("tier") != "certified":
                    errors.append(f"Metric '{mn}' AGY_CERTIFIED tier must be 'certified'")
                for req_k in ("owner", "unit", "output_json_path", "tolerance", "null_policy"):
                    if req_k not in ext:
                        errors.append(f"Metric '{mn}' AGY_CERTIFIED missing '{req_k}'")

    return errors


# ---------------------------------------------------------------------------
# Deterministic Parity Verification Against verify_us_financials.py
# ---------------------------------------------------------------------------

def _close(a: Optional[float], b: Optional[float], tol: float) -> bool:
    if a is None or b is None:
        return False
    return math.isclose(float(a), float(b), abs_tol=tol)


def verify_usstock_parity(
    registry: Dict[str, Any],
    extracted: Dict[str, Any],
    market: Dict[str, Any],
) -> Tuple[List[Dict[str, Any]], List[str]]:
    """Verify every certified metric in metrics_registry.yaml matches verify_us_financials.py."""
    import verify_us_financials as vuf  # noqa: E402

    periods_raw = extracted["periods"]
    computed = [vuf.compute_period_metrics(p) for p in periods_raw]
    latest = computed[-1]
    latest_raw = periods_raw[-1]
    val = vuf.compute_valuation_and_wacc(latest, market)

    inc = latest_raw["income_statement"]
    bs = latest_raw["balance_sheet"]
    cf = latest_raw["cash_flow"]
    tgt = market["target"]
    macro = market["macro"]

    mcap = float(tgt["market_cap"])
    rf = float(macro["risk_free_rate"])
    ebit = float(inc["operating_income"])
    da = abs(float(cf["depreciation_amortization"]))
    ebitda = ebit + da
    ocf = float(cf["ocf"])
    capex = abs(float(cf["capex"]))
    sbc = abs(float(cf.get("sbc") or 0.0))
    total_debt = (
        float(bs.get("short_term_debt") or 0.0)
        + float(bs.get("long_term_debt") or 0.0)
        + float(bs.get("operating_lease_liability_current") or 0.0)
        + float(bs.get("operating_lease_liability_noncurrent") or 0.0)
    )
    total_cash = float(bs.get("cash_and_equivalents") or 0.0) + float(bs.get("short_term_investments") or 0.0)
    net_debt = total_debt - total_cash
    ev = float(tgt.get("enterprise_value") if tgt.get("enterprise_value") is not None else (mcap + net_debt))

    metrics_by_name = {m["name"]: m for m in registry.get("metrics") or []}
    checks: List[Dict[str, Any]] = []
    failures: List[str] = []

    def record(name: str, passed: bool, detail: str) -> None:
        checks.append({"metric": name, "passed": passed, "detail": detail})
        if not passed:
            failures.append(f"{name}: {detail}")

    # 1. enterprise_value
    ext = get_agy_extension(metrics_by_name["enterprise_value"]) or {}
    exp_ev_b = round(ev / 1e9, 2)
    act_ev_b = val["enterprise_value_usd_b"]
    record("enterprise_value", _close(exp_ev_b, act_ev_b, float(ext["tolerance"])), f"expected={exp_ev_b}, actual={act_ev_b}")

    # 2. ev_to_ebit_x
    ext = get_agy_extension(metrics_by_name["ev_to_ebit_x"]) or {}
    exp = round(ev / ebit, 2)
    act = val["multiples"]["ev_to_ebit_x"]
    record("ev_to_ebit_x", _close(exp, act, float(ext["tolerance"])), f"expected={exp}, actual={act}")

    # 3. ev_to_ebitda_x
    ext = get_agy_extension(metrics_by_name["ev_to_ebitda_x"]) or {}
    exp = round(ev / ebitda, 2)
    act = val["multiples"]["ev_to_ebitda_x"]
    record("ev_to_ebitda_x", _close(exp, act, float(ext["tolerance"])), f"expected={exp}, actual={act}")

    # 4. fcf_reported
    ext = get_agy_extension(metrics_by_name["fcf_reported"]) or {}
    fcf_rep = ocf - capex
    exp = round(fcf_rep / 1e6, 1)
    act = latest["scale_usd_m"]["fcf_reported"]
    record("fcf_reported", _close(exp, act, float(ext["tolerance"])), f"expected={exp}, actual={act}")

    # 5. fcf_ex_sbc
    ext = get_agy_extension(metrics_by_name["fcf_ex_sbc"]) or {}
    fcf_true = fcf_rep - sbc
    exp = round(fcf_true / 1e6, 1)
    act = latest["scale_usd_m"]["fcf_ex_sbc"]
    record("fcf_ex_sbc", _close(exp, act, float(ext["tolerance"])), f"expected={exp}, actual={act}")

    # 6. fcf_reported_yield_pct
    ext = get_agy_extension(metrics_by_name["fcf_reported_yield_pct"]) or {}
    exp = round((fcf_rep / mcap) * 100.0, 2)
    act = val["multiples"]["fcf_reported_yield_pct"]
    record("fcf_reported_yield_pct", _close(exp, act, float(ext["tolerance"])), f"expected={exp}, actual={act}")

    # 7. fcf_ex_sbc_yield_pct
    ext = get_agy_extension(metrics_by_name["fcf_ex_sbc_yield_pct"]) or {}
    exp_true_y = round((fcf_true / mcap) * 100.0, 2)
    act_true_y = val["multiples"]["fcf_ex_sbc_yield_pct"]
    record("fcf_ex_sbc_yield_pct", _close(exp_true_y, act_true_y, float(ext["tolerance"])), f"expected={exp_true_y}, actual={act_true_y}")

    # 8. fcf_ex_sbc_yield_vs_10y_pp
    ext = get_agy_extension(metrics_by_name["fcf_ex_sbc_yield_vs_10y_pp"]) or {}
    exp = round(exp_true_y - round(rf * 100.0, 2), 2)
    act = val["multiples"]["fcf_ex_sbc_yield_vs_10y_pp"]
    record("fcf_ex_sbc_yield_vs_10y_pp", _close(exp, act, float(ext["tolerance"])), f"expected={exp}, actual={act}")

    # 9. net_debt_incl_leases
    ext = get_agy_extension(metrics_by_name["net_debt_incl_leases"]) or {}
    exp = round(net_debt / 1e6, 1)
    act = latest["scale_usd_m"]["net_debt"]
    record("net_debt_incl_leases", _close(exp, act, float(ext["tolerance"])), f"expected={exp}, actual={act}")

    # 10. nopat
    ext = get_agy_extension(metrics_by_name["nopat"]) or {}
    pretax = float(inc["pretax_income"])
    tax = float(inc["tax_expense"])
    raw_etr = (tax / pretax) if pretax > 0 else float(ext["etr_default"])
    etr = min(max(raw_etr, float(ext["etr_floor"])), float(ext["etr_cap"]))
    nopat = ebit * (1.0 - etr)
    exp = round(nopat / 1e6, 1)
    act = latest["scale_usd_m"]["nopat"]
    record("nopat", _close(exp, act, float(ext["tolerance"])), f"expected={exp}, actual={act}")

    # 11. roic_pct
    ext = get_agy_extension(metrics_by_name["roic_pct"]) or {}
    ic = total_debt + float(bs["total_equity"]) - total_cash
    exp_roic = round((nopat / ic) * 100.0, 2)
    act_roic = latest["margins_and_quality_pct"]["roic_pct"]
    record("roic_pct", _close(exp_roic, act_roic, float(ext["tolerance"])), f"expected={exp_roic}, actual={act_roic}")

    # 12. roic_minus_wacc_spread_pp
    ext = get_agy_extension(metrics_by_name["roic_minus_wacc_spread_pp"]) or {}
    const_ok = (
        math.isclose(float(ext["default_erp"]), vuf.DEFAULT_ERP, abs_tol=1e-9)
        and math.isclose(float(ext["default_terminal_g"]), vuf.DEFAULT_TERMINAL_G, abs_tol=1e-9)
    )
    exp_spread = round(act_roic - val["wacc_pct"], 2)
    act_spread = val["roic_minus_wacc_spread_pp"]
    record("roic_minus_wacc_spread_pp", const_ok and _close(exp_spread, act_spread, float(ext["tolerance"])), f"const_ok={const_ok}, expected={exp_spread}, actual={act_spread}")

    return checks, failures


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Validate Apache Ossie metrics_registry.yaml for agy-usstock.")
    parser.add_argument("--registry", default=str(SCRIPT_DIR / "metrics_registry.yaml"))
    parser.add_argument("--check-fixtures", action="store_true", help="Run formula parity checks against offline fixtures.")
    args = parser.parse_args(argv)

    registry = load_registry(Path(args.registry))
    errors = validate_ossie_structure(registry, expected_min_metrics=12)
    if errors:
        for err in errors:
            print(f"[FAIL] {err}", file=sys.stderr)
        return 1

    print(f"[OK] Apache Ossie v{registry['version']} structure valid ({len(registry['metrics'])} certified metrics)")

    if args.check_fixtures:
        tests_dir = REPO_ROOT / "tests"
        extracted = json.loads((tests_dir / "sample_us_extracted.json").read_text(encoding="utf-8"))
        market = json.loads((tests_dir / "sample_us_market.json").read_text(encoding="utf-8"))
        checks, failures = verify_usstock_parity(registry, extracted, market)
        for chk in checks:
            tag = "PASS" if chk["passed"] else "FAIL"
            print(f"  [{tag}] {chk['metric']} — {chk['detail']}")
        if failures:
            print(f"[FAIL] {len(failures)} parity check(s) failed.", file=sys.stderr)
            return 1
        print(f"[OK] All {len(checks)} certified metric parity checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
