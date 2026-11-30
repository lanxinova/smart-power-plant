import os
from datetime import datetime
from uuid import uuid4
import pytest
from sqlalchemy import create_engine
from fastapi.testclient import TestClient
from main import app, storage


RULE = dict(
    medium="water",
    point="SIM-01",
    indicator="示例指标",
    unit="mg/L",
    condition="培训",
    version=1,
    effective_from="2026-01-01",
    operator="outside",
    standard_limit=10,
    warning_limit=12,
    abnormal_limit=15,
    lower_standard=6,
    lower_warning=4,
    lower_abnormal=2,
    level=1,
    source="DEMO-A",
    clause="1.1",
)
SAMPLE = dict(
    medium="water",
    point="SIM-01",
    indicator="示例指标",
    unit="mg/L",
    condition="培训",
    sampled_at="2026-02-01T10:00:00Z",
    method="模拟法",
    sample_no="SIM-001",
    value=16,
)


def auth(role):
    return (role, role + "-demo")


@pytest.fixture
def client(tmp_path, monkeypatch):
    # Optional PostgreSQL test database must be disposable.
    url = os.getenv("CHEM_TEST_DATABASE_URL")
    engine = create_engine(url or f"sqlite:///{tmp_path}/test.db")
    schema = "chem_" + uuid4().hex
    if url:
        with engine.begin() as c:
            c.exec_driver_sql(f"CREATE SCHEMA {schema}")
        local = create_engine(url, connect_args={"options": f"-csearch_path={schema}"})
    else:
        local = engine
    monkeypatch.setattr(storage, "engine", local)
    monkeypatch.setenv("CHEM_DEMO", "1")
    try:
        with TestClient(app) as http:
            storage.migrate(local)
            yield http
    finally:
        local.dispose()
        if url:
            with engine.begin() as c:
                c.exec_driver_sql(f"DROP SCHEMA {schema} CASCADE")
        engine.dispose()


def test_full_flow(client):
    post = lambda path, role, body: client.post(
        "/api/" + path, auth=auth(role), json=body
    )
    assert post("rules", "analyst", RULE).status_code == 403
    first = post("rules", "supervisor", RULE)
    assert first.status_code == 201
    assert post("rules", "supervisor", RULE).status_code == 409
    assert (
        post(
            "rules",
            "supervisor",
            dict(RULE, version=2, effective_from="2026-03-01", clause="2.1"),
        ).status_code
        == 201
    )
    assert post("samples", "viewer", SAMPLE).status_code == 403
    sample = post("samples", "analyst", SAMPLE)
    assert sample.status_code == 201 and sample.json()["rule"] == first.json()
    assert post("samples", "analyst", SAMPLE).status_code == 409
    path = "cases/SIM-001/actions"
    action = lambda role, name, rev: post(
        path, role, dict(action=name, revision=rev, note="培训复核记录")
    )
    assert action("viewer", "review", 1).status_code == 403
    assert action("supervisor", "approve", 1).status_code == 409
    assert action("analyst", "report", 1).status_code == 200
    assert action("reviewer", "escalate", 1).status_code == 409
    before = client.get("/api/cases", auth=auth("viewer")).json()[0]
    assert action("reviewer", "escalate", 2).status_code == 200
    for rev, role, name in [
        (3, "reviewer", "review"),
        (4, "supervisor", "approve"),
        (5, "supervisor", "archive"),
    ]:
        assert action(role, name, rev).status_code == 200
    case = client.get("/api/cases", auth=auth("viewer")).json()[0]
    assert (
        case["level"] == 2
        and case["status"] == "archived"
        and len(case["history"]) == 6
    )
    assert datetime.fromisoformat(case["due_at"]) < datetime.fromisoformat(
        before["due_at"]
    )
    assert client.get("/api/audit", auth=auth("viewer")).status_code == 403
    assert len(client.get("/api/audit", auth=auth("supervisor")).json()) == 9


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (0, "abnormal"),
        (3, "warning"),
        (5, "off_standard"),
        (6, "normal"),
        (10, "normal"),
        (11, "off_standard"),
        (13, "warning"),
        (16, "abnormal"),
    ],
)
def test_bands(client, value, expected):
    client.post("/api/rules", auth=auth("supervisor"), json=RULE)
    result = client.post(
        "/api/samples", auth=auth("analyst"), json=dict(SAMPLE, value=value)
    )
    assert result.json()["judgment"] == expected
    assert len(client.get("/api/cases", auth=auth("viewer")).json()) == int(
        expected == "abnormal"
    )


@pytest.mark.parametrize(
    "change",
    [
        {"unit": "ppm"},
        {"value": None},
        {"value": True},
        {"sampled_at": "2025-01-01T00:00:00Z"},
        {"condition": "未知"},
        {"sample_no": "."},
        {"sample_no": ".."},
        {"instrument_id": "X"},
    ],
)
def test_invalid(client, change):
    client.post("/api/rules", auth=auth("supervisor"), json=RULE)
    assert (
        client.post(
            "/api/samples", auth=auth("analyst"), json=dict(SAMPLE, **change)
        ).status_code
        == 422
    )


def test_nonfinite_and_auth(client):
    import json

    assert client.get("/api/rules").status_code == 401
    for bad in [float("inf"), float("-inf"), float("nan")]:
        assert (
            client.post(
                "/api/samples",
                auth=auth("analyst"),
                content=json.dumps(dict(SAMPLE, value=bad)),
                headers={"Content-Type": "application/json"},
            ).status_code
            == 422
        )


@pytest.mark.parametrize("medium", ["water", "steam", "oil"])
def test_paired_comparison(client, medium):
    rule = dict(
        RULE,
        medium=medium,
        basis="deviation",
        operator="ge",
        lower_standard=None,
        lower_warning=None,
        lower_abnormal=None,
    )
    assert (
        client.post("/api/rules", auth=auth("supervisor"), json=rule).status_code == 201
    )
    sample = dict(
        SAMPLE,
        medium=medium,
        basis="deviation",
        instrument_id="SIM-I",
        instrument_value=1,
    )
    r = client.post("/api/samples", auth=auth("analyst"), json=sample)
    assert r.json()["evaluated_value"] == 15 and r.json()["judgment"] == "abnormal"
