import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi import HTTPException
from fastapi.testclient import TestClient
from pydantic import ValidationError

from portal.accounts import account
from portal.app import create
from portal.alarms import events
from portal.catalog import MODULES
from portal.cost import Case, optimize
from portal.queries import parse, answer, Question, ALIASES
from portal.telemetry import POINTS, Scenario, sample


class Alarms(unittest.TestCase):
    def test_lifecycle_and_scope(self):
        result = events(755, Scenario.cooling, MODULES)
        self.assertEqual(len(result), 6)
        self.assertEqual(len(result[2]["related"]), 2)
        self.assertIsNone(result[2]["clear"])
        self.assertTrue(all(r["clear"] for r in result[3:]))
        self.assertFalse(events(755, Scenario.normal, MODULES))
        self.assertTrue(all(not r["related"] for r in events(755, Scenario.cooling, ["efficiency"])))
        self.assertTrue(all(r["clear"] for r in events(1100, Scenario.cooling, MODULES)))
        self.assertEqual(len(events(699, Scenario.cooling, MODULES)), 3)

    def test_ack_is_durable_scoped_and_idempotent(self):
        with tempfile.TemporaryDirectory() as tmp:
            users = {name: account(name, "temporary password", MODULES, role)
                     for name, role in [("a", "operator"), ("b", "operator"), ("c", "viewer")]}
            config = {"secure": False, "users": users, "services": {},
                      "alarm_database": str(Path(tmp)/"test.db")}

            def session(name):
                client = TestClient(create(config), headers={"x-plant": "1"})
                client.post("/api/login", json={"username": name, "password": "temporary password"})
                return client

            first = session("a")
            with patch("portal.alarms.time.time", return_value=755):
                row = first.get("/api/alarms").json()["events"][0]
                url = "/api/alarms/" + row["id"] + "/ack?scenario=cooling"
                one = first.post(url).json()
                self.assertEqual(one["by"], "a")
                self.assertIsNone(first.get("/api/alarms").json()["events"][0]["clear"])
                self.assertEqual(session("b").post(url).json(), one)
                self.assertEqual(session("c").post(url).status_code, 403)
                self.assertEqual(first.post(url.replace("cooling", "loss")).status_code, 404)


class QA(unittest.TestCase):
    def test_dictionary_and_aliases(self):
        self.assertEqual(POINTS.keys(), ALIASES.keys())
        for key, spec in POINTS.items():
            for q in [spec.name, key] + list(ALIASES[key]):
                with self.subTest(question=q):
                    self.assertEqual(parse(q)[0], key)

    def test_stat_and_scope(self):
        q = Question(question="近五分钟燃机出力平均值")
        result = answer(q, MODULES, 900)
        self.assertEqual(result["point"], "P01.GT01.P")
        expected = sum(sample(t)["P01.GT01.P"]["value"] for t in range(605, 901, 5))/60
        self.assertAlmostEqual(result["value"], expected, places=3)
        with self.assertRaises(HTTPException):
            answer(q, ["water"], 900)

    def test_loss_does_not_turn_into_zero(self):
        for q in ("当前全厂总出力","近五分钟燃机出力趋势"):
            result = answer(Question(question=q, scenario="loss"), MODULES, 900)
            self.assertIsNone(result["value"])
        result = answer(Question(question="近五分钟燃机出力均值", scenario="loss"), MODULES, 900)
        self.assertEqual(result["valid"], 19)

    def test_refusals(self):
        for q in ("请关闭燃机", "昨天的燃煤出力", "提高全厂出力", "近30分钟煤机负荷",
                  "未知", "全厂出力和燃机出力", "近五分钟烟气氧量最大最小值", "明天燃煤负荷"):
            with self.subTest(question=q), self.assertRaises(HTTPException):
                parse(q)


class Economics(unittest.TestCase):
    def test_manual_balance(self):
        r = optimize(Case())
        self.assertEqual(r["cases"], 121)
        self.assertEqual(r["base"]["cost"], 299100)
        self.assertEqual(r["best"]["coal_mw"], 521)
        self.assertEqual(r["difference"], 932.34)
        self.assertEqual(r["best"]["coal_mw"]+r["best"]["gas_mw"], 750)

    def test_limits_and_tariff(self):
        for demand, base in [(420,300),(960,570),(750,480)]:
            frozen = optimize(Case(coal_now=base, demand=demand, movement=0))
            self.assertEqual(frozen["difference"], 0)
        a, b = optimize(Case()), optimize(Case(tariff=-50))
        self.assertLess(b["best"]["margin"], 0)
        self.assertEqual(a["best"]["coal_mw"], b["best"]["coal_mw"])
        self.assertEqual(optimize(Case(gas_price=0))["best"]["coal_mw"], 420)
        self.assertEqual(optimize(Case(coal_price=0))["best"]["coal_mw"], 540)

    def test_infeasible_and_invalid(self):
        with self.assertRaises(HTTPException):
            optimize(Case(coal_now=570,demand=420))
        for value in (float("nan"), float("inf"), -1, True):
            with self.assertRaises(ValidationError):
                Case(coal_price=value)
