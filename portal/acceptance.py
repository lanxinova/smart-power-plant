"""Read and calculate only on the fixed local demo endpoint, with a bounded workload."""
from concurrent.futures import ThreadPoolExecutor
from getpass import getpass
import json
import math
import os
from time import perf_counter

import httpx

from .catalog import MODULES


def measure(client, workload, workers):
    def request(job):
        path, data, required = job
        start = perf_counter()
        try:
            r = client.get(path) if data is None else client.post(path, json=data)
            r.raise_for_status()
            if not required <= r.json().keys():
                raise ValueError("incomplete response")
            return (perf_counter() - start)*1000, None
        except (ValueError, httpx.HTTPError, AttributeError) as exc:
            return None, (path, type(exc).__name__)

    start = perf_counter()
    with ThreadPoolExecutor(max_workers=workers) as pool:
        results = list(pool.map(request, workload))
    elapsed = perf_counter()-start
    times = sorted(t for t, e in results if not e)
    failures = [e for _, e in results if e]

    def percentile(q):
        return round(times[math.ceil(len(times)*q)-1], 2) if times else None

    return {"requests": len(results), "concurrency": workers, "success": len(times),
            "p50_ms": percentile(.5), "p95_ms": percentile(.95), "max_ms": percentile(1),
            "seconds": round(elapsed, 3), "success_per_second": round(len(times)/elapsed, 2),
            "errors": failures[:5]}


def verify(client):
    def flow(kind):
        res = client.post("flows/" + kind, json={})
        res.raise_for_status()
        return res.json()
    first = flow("coal")
    assert first == flow("coal"), "repeat changed identifiers or readings"
    assert first["metrics"]["净效率 · %"] == 41.279
    assert first["metrics"]["加权热值 · kJ/kg"] == 19259.28
    gas = flow("gas")
    assert gas["metrics"]["联合循环效率 · %"] == 59.43
    assert gas["metrics"]["修正出力 · MW"] == 281.809
    assert client.post("flows/coal", json={"load": 601}).status_code == 422
    assert client.post("ask", json={"question": "请关闭燃机"}).status_code == 422
    assert client.post("cost", json={}).json()["difference"] == 932.34
    assert client.get("telemetry?scenario=loss&end=900").json()["frames"][-1]["values"]["P01.BUS01.P"]["value"] is None
    mixed = [("telemetry", None, {"points","frames"}), ("alarms", None, {"events"}),
             ("ask", {"question": "近五分钟燃机出力平均值"}, {"point","value"}),
             ("cost", {}, {"base","best","difference"}), ("me", None, {"modules"})]
    modules = [("modules/" + k, None, {"metrics","received"}) for k in MODULES]
    reports = {"mixed": measure(client, mixed*60, 12), "modules": measure(client, modules*3, 4)}
    print(json.dumps(reports, indent=2))
    if any(r["errors"] for r in reports.values()):
        raise SystemExit("failed requests")


def main():
    password = os.getenv("PLANT_TEST_PASSWORD") or getpass("operator 密码 > ")
    with httpx.Client(base_url="http://127.0.0.1:18860/api/", timeout=35, trust_env=False,
                      headers={"X-Plant":"1"}) as client:
        client.post("login", json={"username": "operator", "password": password}).raise_for_status()
        try:
            verify(client)
        finally:
            client.post("logout").raise_for_status()
        assert client.get("me").status_code == 401


if __name__ == "__main__":
    main()
