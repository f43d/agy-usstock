#!/usr/bin/env python3
"""
Offline Unit & Parity Tests for agy-usstock Apache Ossie Certified Metric Registry.
Compatible with both `python3 -m unittest` and `pytest`.
"""

from __future__ import annotations

import copy
import json
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = REPO_ROOT / "scripts"
TESTS_DIR = REPO_ROOT / "tests"

if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import validate_metrics_registry as vmr  # noqa: E402


class TestUsStockMetricRegistry(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.registry_path = SCRIPTS_DIR / "metrics_registry.yaml"
        cls.registry = vmr.load_registry(cls.registry_path)
        cls.extracted = json.loads((TESTS_DIR / "sample_us_extracted.json").read_text(encoding="utf-8"))
        cls.market = json.loads((TESTS_DIR / "sample_us_market.json").read_text(encoding="utf-8"))

    def test_ossie_structure_and_12_certified_metrics(self) -> None:
        errors = vmr.validate_ossie_structure(self.registry, expected_min_metrics=12)
        self.assertEqual(errors, [], f"Registry structure errors: {errors}")
        self.assertEqual(len(self.registry["metrics"]), 12)
        self.assertTrue(str(self.registry["version"]).startswith("0.3."))

    def test_all_12_formulas_match_verify_us_financials(self) -> None:
        checks, failures = vmr.verify_usstock_parity(self.registry, self.extracted, self.market)
        self.assertEqual(len(checks), 12)
        self.assertEqual(failures, [], f"Formula parity failures: {failures}")

    def test_negative_erp_drift_is_caught(self) -> None:
        mutated = copy.deepcopy(self.registry)
        for m in mutated["metrics"]:
            if m["name"] == "roic_minus_wacc_spread_pp":
                vmr.get_agy_extension(m)["default_erp"] = 0.08
        _, failures = vmr.verify_usstock_parity(mutated, self.extracted, self.market)
        self.assertTrue(
            any("roic_minus_wacc_spread_pp" in f for f in failures),
            f"Expected ERP drift failure, got: {failures}",
        )

    def test_parser_rejects_duplicate_keys_and_legacy_wrapper(self) -> None:
        with self.assertRaises(ValueError):
            vmr.parse_yaml_stdlib('version: "0.3.0.dev0"\nversion: "0.3.0.dev0"\n')

        bad = copy.deepcopy(self.registry)
        bad["semantic_model"] = {"name": "legacy"}
        errors = vmr.validate_ossie_structure(bad, expected_min_metrics=12)
        self.assertTrue(any("semantic_model" in e for e in errors))

    def test_cli_check_fixtures_exits_zero(self) -> None:
        rc = vmr.main(["--registry", str(self.registry_path), "--check-fixtures"])
        self.assertEqual(rc, 0)


if __name__ == "__main__":
    unittest.main()
