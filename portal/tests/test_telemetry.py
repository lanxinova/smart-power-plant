import unittest
from fastapi.testclient import TestClient
from portal.accounts import account
from portal.app import create
from portal.telemetry import POINTS, POWER, Scenario, sample, window


class Telemetry(unittest.TestCase):
    def test_all_phases(self):
        for mode in Scenario:
            for step in range(120):
                data = sample(600 + 5 * step, mode)
                self.assertEqual(data.keys(), POINTS.keys())
                for key, item in data.items():
                    value = item["value"]
                    if value is None:
                        self.assertEqual(item["quality"], "FAULT")
                        continue
                    self.assertTrue(POINTS[key].low <= value <= POINTS[key].high, key)
                total = data["P01.BUS01.P"]["value"]
                if data[POWER[1]]["value"] is None:
                    self.assertIsNone(total)
                else:
                    self.assertAlmostEqual(total, sum(data[k]["value"] for k in POWER))

    def test_replay(self):
        data = window(["efficiency"], 900, 60, "normal")
        self.assertEqual(data, window(["efficiency"], 900, 60, "normal"))
        self.assertNotIn("P01.BUS01.P", data["points"])
        self.assertEqual([f["epoch"] for f in data["frames"]], list(range(605, 901, 5)))
        self.assertTrue(all(f["utc"].endswith("Z") for f in data["frames"]))
        with self.assertRaises(ValueError):
            sample(901)

    def test_api_bounds_and_scope(self):
        u = account("guest", "test portal pass", ["water"])
        client = TestClient(create({"users": {"guest": u}, "services": {}, "secure": False}))
        self.assertEqual(client.get("/api/telemetry").status_code, 401)
        client.post("/api/login", json={"username": "guest", "password": "test portal pass"},
                    headers={"x-plant": "1"})
        for arg in ("count=121", "count=-1", "end=601", "end=4102444800", "scenario=invalid"):
            self.assertEqual(client.get("/api/telemetry?" + arg).status_code, 422)
        result = client.get("/api/telemetry?end=900").json()
        self.assertEqual(list(result["points"]), ["P01.RO01.F"])
        self.assertTrue(result["replay"])
        self.assertEqual(list(result["frames"][0]["values"]), ["P01.RO01.F"])
