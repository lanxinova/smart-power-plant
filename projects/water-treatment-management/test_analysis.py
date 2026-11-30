import copy
import json
import unittest
from pathlib import Path

from analysis import analyze


class WaterTreatmentTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(Path(__file__).with_name("demo.json").read_text())

    def test_weighted_cost_and_water_balance(self):
        result = analyze(self.data)
        self.assertEqual(result["totals"]["water_recovery_pct"], 75)
        self.assertEqual(result["totals"]["cost_per_product_m3"], 0.5)
        self.assertEqual(result["shifts"][0]["relative_permeability_pct"], 80)
        self.assertEqual(result["shifts"][1]["relative_permeability_pct"], None)

    def test_zero_output(self):
        row = self.data["shifts"][0]
        row.update(product_m3=0, discharge_m3=row["feed_m3"], status="idle")
        self.assertIsNone(analyze(self.data)["shifts"][0]["cost_per_product_m3"])

    def test_invalid_records(self):
        for field, value in [("feed_m3", 999), ("power_kwh", float("nan")), ("feed_m3", True),
                             ("device", "unknown"), ("started_at", "2026-01-01T00:00:00")]:
            with self.subTest(field=field, value=value):
                data = copy.deepcopy(self.data)
                data["shifts"][0][field] = value
                with self.assertRaises(ValueError):
                    analyze(data)

    def test_overlap_and_incompatible_baseline(self):
        self.data["shifts"][0]["condition"] = "another"
        self.assertIsNone(analyze(self.data)["shifts"][0]["relative_permeability_pct"])
        self.data["shifts"].append(dict(self.data["shifts"][0], shift_id="duplicate"))
        with self.assertRaises(ValueError):
            analyze(self.data)
