import unittest
import httpx
from fastapi.testclient import TestClient
from portal.accounts import account
from portal.app import create, TTL
from portal.catalog import MODULES, project


class Portal(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.users = {"ops": account("ops", "test portal pass", MODULES, "operator"),
                     "guest": account("guest", "test portal pass", ["water"])}

    def setUp(self):
        self.now = 0
        self.calls = []
        self.bad = False
        self.services = {k: {"url": "http://" + k, "username": "reader", "password": "private"}
                         for k in MODULES}
        app = create({"users": self.users, "services": self.services},
                     httpx.MockTransport(self.backend), lambda: self.now)
        self.client = TestClient(app, base_url="https://plant", headers={"X-Plant": "1"})

    def backend(self, request):
        self.calls.append(request)
        key = request.url.host
        mod = MODULES[key]
        if self.bad:
            return httpx.Response(401, text="private")
        if request.method == "POST":
            self.assertIn("application/json" if key == "turbine" else "application/x-www-form-urlencoded",
                          request.headers["content-type"])
            return httpx.Response(200, json={"data": {"access_token": "private"}})
        self.assertEqual(request.url.path, mod.path)
        if mod.auth == "basic":
            self.assertTrue(request.headers["authorization"].startswith("Basic "))
            return httpx.Response(200, json=[{"password": "private"}])
        self.assertEqual(request.headers["authorization"], "Bearer private")
        body = {"hidden": "private"}
        for field in mod.fields:
            target = body
            *path, leaf = field.split(".")
            for part in path:
                target = target.setdefault(part, {})
            target[leaf] = 2
        return httpx.Response(200, json={"data": body})

    def login(self, name="ops"):
        res = self.client.post("/api/login", json={"username": name, "password": "test portal pass"})
        self.assertEqual(res.status_code, 200)
        self.assertNotIn("private", res.text)
        return res

    def test_all_modules(self):
        self.assertEqual(len(self.login().json()["modules"]), 12)
        for key in MODULES:
            res = self.client.get("/api/modules/" + key)
            self.assertEqual(res.status_code, 200, key)
            self.assertNotIn("private", res.text)
            self.assertTrue(res.json()["metrics"])

    def test_scope_and_revocation(self):
        self.assertEqual(self.client.get("/api/modules/water").status_code, 401)
        login = self.login("guest")
        for flag in ["HttpOnly", "Secure", "SameSite=strict"]:
            self.assertIn(flag, login.headers["set-cookie"])
        self.assertEqual(len(login.json()["modules"]), 1)
        self.assertEqual(self.client.get("/api/modules/yard").status_code, 403)
        self.assertFalse(self.calls)
        old = self.client.cookies.get("__Host-plant")
        self.client.post("/api/logout")
        self.client.cookies.set("__Host-plant", old)
        self.assertEqual(self.client.get("/api/me").status_code, 401)

    def test_expiry_and_origin(self):
        self.login()
        self.assertEqual(self.client.post("/api/logout", headers={"origin": "https://other"}).status_code, 403)
        self.now += TTL
        self.assertEqual(self.client.get("/api/me").status_code, 401)

    def test_failed_upstream(self):
        self.login()
        self.services.pop("yard")
        self.assertEqual(self.client.get("/api/modules/yard").status_code, 503)
        self.bad = True
        result = self.client.get("/api/modules/quality")
        self.assertEqual(result.status_code, 502)
        self.assertNotIn("private", result.text)

    def test_throttle(self):
        data = {"username": "guest", "password": "wrong"}
        for _ in range(10):
            self.assertEqual(self.client.post("/api/login", json=data).status_code, 401)
        self.assertEqual(self.client.post("/api/login", json=data).status_code, 429)
        self.now += 61
        self.login()

    def test_input_not_echoed(self):
        result = self.client.post("/api/login", json={"password": "private"})
        self.assertEqual(result.status_code, 422)
        self.assertNotIn("private", result.text)

    def test_missing_null_and_zero_differ(self):
        fields = {k: 0 for k in MODULES['metering'].fields}
        fields['latest_hhv_mj_nm3'] = None
        metrics = project(MODULES['metering'], fields)
        self.assertIsNone(metrics[-1]['value'])
        self.assertEqual(metrics[0]['value'], 0)
        fields.pop('running_stations')
        with self.assertRaises(KeyError):
            project(MODULES['metering'], fields)

    def test_session_rotation(self):
        self.login()
        old = self.client.cookies.get('__Host-plant')
        self.login('guest')
        self.assertNotEqual(old, self.client.cookies.get('__Host-plant'))
        self.client.cookies.clear()
        self.client.cookies.set('__Host-plant', old)
        self.assertEqual(self.client.get('/api/me').status_code, 401)
