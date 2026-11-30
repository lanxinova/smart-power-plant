"""Replay on a disposable, loopback equipment-inspection demo (writes synthetic records)."""
import argparse
import json
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import urlencode
from urllib.request import Request, urlopen


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("askdoc", type=Path)
    parser.add_argument("--port", type=int, default=8003)
    args = parser.parse_args()
    base = f"http://127.0.0.1:{args.port}/api"
    with urlopen(Request(base + "/auth/login", data=urlencode(
            {"username": "admin", "password": "admin123"}).encode()), timeout=10) as response:
        token = json.load(response)["access_token"]

    def api(path, payload=None, method=None):
        body = json.dumps(payload).encode() if payload is not None else None
        req = Request(base + path, data=body, method=method, headers={
            "Content-Type": "application/json", "Authorization": f"Bearer {token}"})
        with urlopen(req, timeout=10) as response:
            return json.load(response)["data"]

    with TemporaryDirectory() as local:
        cli = [sys.executable, str(args.askdoc / "ask_doc.py"), "clauses", "--db", local + "/demo.db"]
        equipment = api("/equipments", {"name": "PP121培训测点", "equipment_system": "AUXILIARY"})
        route = api("/routes", {"name": "PP121培训路线", "points": [
            {"equipment_id": equipment["id"], "check_items": [{"name": "核对虚构样本编号"}]}]})
        point = route["points"][0]["id"]
        tasks = []
        for version in ["v1", "v2"]:
            sample = args.askdoc / "examples" / "clauses" / f"demo-{version}.json"
            subprocess.run(cli + ["import", str(sample)], check=True, stdout=subprocess.DEVNULL)
            reference = json.loads(subprocess.check_output(cli + ["cite", "DEMO-REG", version, "1.1"]))
            api(f"/routes/points/{point}", {"citation": reference}, "PUT")
            task = api("/tasks/generate", {"route_id": route["id"], "scheduled_at": "2030-01-01T08:00:00"})
            tasks.append((task["id"], reference))
        for task_id, reference in tasks:
            path = f"/tasks/{task_id}"
            assert api(path)["pending_points"][0]["citation"] == reference
            api(path + "/records", {"point_id": point, "status": "NORMAL"})
            detail = api(path)
            assert detail["status"] == "COMPLETED" and detail["records"][0]["citation"] == reference
            print(f"培训任务 {task_id}: {reference['version']} 第 {reference['page']} 页，录入前后引用一致")


if __name__ == "__main__":
    main()
