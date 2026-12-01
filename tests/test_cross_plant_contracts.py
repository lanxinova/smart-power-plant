"""燃煤与燃气双条线跨仓契约核验脚本单元测试。"""
from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import verify_cross_plant_contracts as contracts  # noqa: E402


class CrossPlantContractsTest(unittest.TestCase):
    def test_canonical_sha256_is_deterministic_and_detects_tamper(self):
        body = {"b": 2, "a": 1, "nested": {"y": 3.5, "x": "ok"}}
        digest = contracts.canonical_sha256(body)
        self.assertEqual(len(digest), 64)
        self.assertTrue(contracts.verify_digest({**body, "content_sha256": digest}))
        self.assertFalse(contracts.verify_digest({**body, "a": 9, "content_sha256": digest}))
        self.assertFalse(contracts.verify_digest({**body, "content_sha256": "short"}))

    def test_coal_line_contracts_pass(self):
        res = contracts.verify_coal_line_contracts()
        self.assertEqual(res["status"], "PASS")
        self.assertEqual(res["schema_version"], "yard-accounting/v1")
        self.assertTrue(res["tamper_rejected"])
        self.assertTrue(res["confounding_zeroed"])
        self.assertAlmostEqual(res["weighted_lhv_kcal_kg"], 5050.0, places=2)
        self.assertAlmostEqual(res["weighted_lhv_kj_kg"], 21143.34, places=2)

    def test_gas_line_contracts_pass(self):
        res = contracts.verify_gas_line_contracts()
        self.assertEqual(res["status"], "PASS")
        self.assertEqual(res["schema_version"], "gas-metering-lineage/v1")
        self.assertTrue(res["basis_conservation_verified"])
        self.assertTrue(res["tamper_rejected"])
        self.assertGreater(res["iso_corrected_gt_mw"], 268.0)
        self.assertGreater(res["combined_cycle_efficiency"], 0.55)

    def test_cli_json_output(self):
        proc = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "verify_cross_plant_contracts.py"), "--json"],
            capture_output=True,
            text=True,
            check=True,
        )
        data = json.loads(proc.stdout)
        self.assertEqual(data["coal_line"]["status"], "PASS")
        self.assertEqual(data["gas_line"]["status"], "PASS")
        self.assertIn("DCS", data["boundary_notice"])


if __name__ == "__main__":
    unittest.main()
