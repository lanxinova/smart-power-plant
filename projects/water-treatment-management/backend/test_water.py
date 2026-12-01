"""双库（SQLite / PostgreSQL）制水台账、水量闭合、角色隔离与异常复核闭环回归测试。"""
import base64
import json
import os
from pathlib import Path
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text

import main
import storage


def _basic(role: str, password: str | None = None) -> dict[str, str]:
    pw = password if password is not None else f"{role}-demo"
    token = base64.b64encode(f"{role}:{pw}".encode("utf-8")).decode("ascii")
    return {"Authorization": f"Basic {token}"}


@pytest.fixture(params=["sqlite", "postgresql"])
def water_client(request, tmp_path, monkeypatch):
    monkeypatch.setenv("WATER_DEMO", "1")
    admin_engine = None
    schema = None
    if request.param == "postgresql":
        url = os.getenv("WATER_TEST_DATABASE_URL")
        if not url:
            pytest.skip("Set WATER_TEST_DATABASE_URL for PostgreSQL water treatment tests")
        schema = "water_test_" + uuid4().hex
        admin_engine = create_engine(url)
        with admin_engine.begin() as conn:
            conn.execute(text(f'CREATE SCHEMA "{schema}"'))
        eng = create_engine(url, connect_args={"options": f"-csearch_path={schema}"})
    else:
        eng = create_engine(
            f"sqlite:///{tmp_path / 'water_test.db'}",
            connect_args={"check_same_thread": False},
        )

    monkeypatch.setattr(storage, "engine", eng)
    try:
        with TestClient(main.app) as client:
            yield client
    finally:
        eng.dispose()
        if admin_engine is not None and schema is not None:
            with admin_engine.begin() as conn:
                conn.execute(text(f'DROP SCHEMA "{schema}" CASCADE'))
            admin_engine.dispose()


def _demo_line_payload() -> dict:
    demo = json.loads((Path(__file__).resolve().parents[1] / "demo.json").read_text(encoding="utf-8"))
    return {
        "line_id": "LINE-SIM-UF01",
        "name": "模拟一号超滤制水线",
        "nodes": demo["nodes"],
        "edges": demo["edges"],
        "baseline": {
            **demo["baseline"],
            "warn_permeability_pct": 85.0,
            "abnormal_permeability_pct": 75.0,
            "min_recovery_pct": 70.0,
        },
        "tariff": demo["tariff"],
    }


def test_rbac_water_balance_summary_matches_cli_and_anomaly_closure(water_client):
    client = water_client
    demo = json.loads((Path(__file__).resolve().parents[1] / "demo.json").read_text(encoding="utf-8"))

    # 未认证与只读越权检查
    assert client.get("/api/lines").status_code == 401
    assert client.get("/api/lines", headers=_basic("viewer")).status_code == 200
    assert client.get("/api/audit", headers=_basic("viewer")).status_code == 403
    assert client.get("/api/audit", headers=_basic("operator")).status_code == 403

    line_body = _demo_line_payload()
    assert client.post("/api/lines", headers=_basic("operator"), json=line_body).status_code == 403
    line_resp = client.post("/api/lines", headers=_basic("supervisor"), json=line_body)
    assert line_resp.status_code == 201, line_resp.text
    assert client.post("/api/lines", headers=_basic("supervisor"), json=line_body).status_code == 409

    # 录入 demo.json 的两个班次：首班相对渗透率 80%（低于 85% 预警线），自动开启 WARNING 异常单
    s1 = {**demo["shifts"][0], "line_id": "LINE-SIM-UF01"}
    s2 = {**demo["shifts"][1], "line_id": "LINE-SIM-UF01"}

    assert client.post("/api/shifts", headers=_basic("viewer"), json=s1).status_code == 403
    r1 = client.post("/api/shifts", headers=_basic("operator"), json=s1)
    assert r1.status_code == 201, r1.text
    assert r1.json()["relative_permeability_pct"] == 80.0
    assert r1.json()["anomaly"]["severity"] == "WARNING"
    assert r1.json()["anomaly"]["status"] == "OPEN"

    # 重叠时间段班次与不闭合水量均被拒绝
    overlapping = {**s2, "shift_id": "SIM-OVERLAP", "started_at": "2026-01-01T07:30:00Z"}
    assert client.post("/api/shifts", headers=_basic("operator"), json=overlapping).status_code == 409

    unbalanced = {**s2, "shift_id": "SIM-UNBAL", "started_at": "2026-01-01T16:00:00Z", "ended_at": "2026-01-02T00:00:00Z", "feed_m3": 100.5}
    assert client.post("/api/shifts", headers=_basic("operator"), json=unbalanced).status_code == 422

    r2 = client.post("/api/shifts", headers=_basic("operator"), json=s2)
    assert r2.status_code == 201, r2.text
    assert r2.json()["relative_permeability_pct"] is None
    assert r2.json()["unavailable_reason"] == "基线工况不符"

    # 汇总结果与离线 analysis.py demo.json 完全一致（回收率 75%、单位产水成本 0.50 元/m³）
    summary = client.get("/api/lines/LINE-SIM-UF01/summary", headers=_basic("viewer"))
    assert summary.status_code == 200
    totals = summary.json()["totals"]
    assert totals["product_m3"] == 225.0
    assert totals["direct_cost_cny"] == 112.5
    assert totals["water_recovery_pct"] == 75.0
    assert totals["cost_per_product_m3"] == 0.5
    assert len(summary.json()["trend_series"]) == 2

    # 异常复核闭环：operator 提交处置 -> reviewer 退回 -> operator 重交 -> reviewer 复核关闭
    assert (
        client.post(
            "/api/anomalies/SIM-01/review",
            headers=_basic("reviewer"),
            json={"revision": 1, "passed": True, "review_note": "未处置不能直接关闭"},
        ).status_code
        == 409
    )
    act1 = client.post(
        "/api/anomalies/SIM-01/action",
        headers=_basic("operator"),
        json={"revision": 1, "action_note": "模拟执行常规水力反洗"},
    )
    assert act1.status_code == 200
    assert act1.json()["status"] == "ACTION_TAKEN"
    assert act1.json()["revision"] == 2

    # operator 无复核权限，旧 revision 冲突返回 409
    assert (
        client.post(
            "/api/anomalies/SIM-01/review",
            headers=_basic("operator"),
            json={"revision": 2, "passed": True, "review_note": "越权"},
        ).status_code
        == 403
    )
    assert (
        client.post(
            "/api/anomalies/SIM-01/review",
            headers=_basic("reviewer"),
            json={"revision": 1, "passed": True, "review_note": "过期版本"},
        ).status_code
        == 409
    )

    ret = client.post(
        "/api/anomalies/SIM-01/review",
        headers=_basic("reviewer"),
        json={"revision": 2, "passed": False, "review_note": "模拟复测跨膜压差仍偏高，退回执行药洗"},
    )
    assert ret.status_code == 200
    assert ret.json()["status"] == "RETURNED"

    act2 = client.post(
        "/api/anomalies/SIM-01/action",
        headers=_basic("operator"),
        json={"revision": 3, "action_note": "模拟执行次氯酸钠化学加强反洗并排气"},
    )
    assert act2.status_code == 200

    closed = client.post(
        "/api/anomalies/SIM-01/review",
        headers=_basic("reviewer"),
        json={"revision": 4, "passed": True, "review_note": "模拟复测相对渗透率恢复至92%，准予销号"},
    )
    assert closed.status_code == 200
    assert closed.json()["status"] == "VERIFIED"
    assert len(closed.json()["history"]) == 5

    audit = client.get("/api/audit", headers=_basic("reviewer"))
    assert audit.status_code == 200
    assert len(audit.json()) >= 6
