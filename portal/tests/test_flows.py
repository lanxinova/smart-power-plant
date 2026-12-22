import unittest
from fastapi.testclient import TestClient
import httpx

from portal.accounts import account
from portal.app import create
from portal.catalog import MODULES
from portal.flows import Inputs, gas


class Flows(unittest.TestCase):
    def test_permissions(self):
        for role, scope, expected in [("viewer", MODULES, 403), ("operator", ["quality"], 403),
                                      ("operator", MODULES, 503)]:
            app = create({"services": {}, "users": {"ops": account("ops", "test portal pass", scope, role)}})
            client = TestClient(app, base_url="https://plant", headers={"x-plant": "1"})
            self.assertEqual(client.post("/api/flows/gas", json={}).status_code, 401)
            client.post("/api/login", json={"username": "ops", "password": "test portal pass"})
            self.assertEqual(client.post("/api/flows/coal", json={}).status_code, expected)
            for invalid in ({"load": 601}, {"load": True}, {"url": "https://example.com"}):
                self.assertEqual(client.post("/api/flows/coal", json=invalid).status_code, 422)


class Gas(unittest.IsolatedAsyncioTestCase):
    async def test_reject_mismatched_receipt(self):
        def backend(request):
            if request.method == "GET":
                return httpx.Response(200, json={"station_code": "MS-01", "gc_analyzer_code": "GC-01",
                    "metering_reading_id": 1, "gc_reading_id": 1, "content_sha256": "a" * 64})
            return httpx.Response(200, json={"digest_verified": True, "content_sha256": "b" * 64})
        async with httpx.AsyncClient(base_url="http://demo", transport=httpx.MockTransport(backend)) as client:
            with self.assertRaises(ValueError):
                await gas({"metering": client, "turbine": client}, Inputs())
