"""离线制水管理工作台后端：双库台账、角色权限、膜渗透率/回收率异常闭环与趋势汇总。"""
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
import json
import os
import secrets
from typing import Annotated, Literal, Optional
from uuid import uuid4

from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from pydantic import (
    AwareDatetime,
    BaseModel,
    ConfigDict,
    Field,
    FiniteFloat,
    StrictBool,
    StrictInt,
    StringConstraints,
    model_validator,
)
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

import storage

ROLES = ("viewer", "operator", "reviewer", "supervisor")
CodeStr = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=60)]
LabelStr = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=160)]
Num = Annotated[FiniteFloat, Field(strict=True, ge=0, le=1_000_000_000_000)]
PosNum = Annotated[FiniteFloat, Field(strict=True, gt=0, le=1_000_000_000_000)]
Pct = Annotated[FiniteFloat, Field(strict=True, gt=0, le=100)]


@asynccontextmanager
async def lifespan(app: FastAPI):
    storage.migrate(storage.engine)
    yield


app = FastAPI(title="离线制水管理工作台", lifespan=lifespan)
security = HTTPBasic()


@app.exception_handler(RequestValidationError)
async def handle_validation_error(request, exc):
    return JSONResponse(
        status_code=422,
        content={"detail": [{"loc": list(e["loc"]), "msg": e["msg"]} for e in exc.errors()]},
    )


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def dec(value: float | int | Decimal) -> Decimal:
    try:
        res = Decimal(str(value))
    except InvalidOperation as exc:
        raise ValueError("数值格式无效") from exc
    if not res.is_finite():
        raise ValueError("数值必须有限")
    return res


def ratio(numerator: Decimal, denominator: Decimal) -> float | None:
    return float(round(numerator / denominator, 6)) if denominator else None


def identity(credentials: HTTPBasicCredentials = Depends(security)) -> str:
    role = credentials.username
    if role in ROLES:
        password = os.getenv("WATER_" + role.upper() + "_PASSWORD")
        if not password and os.getenv("WATER_DEMO") == "1":
            password = role + "-demo"
        if password and secrets.compare_digest(
            password.encode("utf-8"), credentials.password.encode("utf-8")
        ):
            return role
    raise HTTPException(401, "身份验证失败", headers={"WWW-Authenticate": "Basic"})


def require_roles(actor: str, *permitted: str) -> None:
    if actor not in permitted:
        raise HTTPException(403, "当前角色无此权限")


def record_audit(conn, actor: str, action: str, subject: str) -> None:
    conn.execute(
        text(
            "INSERT INTO water_audit (id, occurred_at, actor, action, subject) "
            "VALUES (:id, :occurred_at, :actor, :action, :subject)"
        ),
        {
            "id": str(uuid4()),
            "occurred_at": now_iso(),
            "actor": actor,
            "action": action,
            "subject": subject,
        },
    )


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class TopologyNode(StrictModel):
    id: CodeStr
    name: LabelStr


class BaselineSpec(StrictModel):
    device: CodeStr
    condition: CodeStr
    flux_lmh: PosNum
    tmp_bar: PosNum
    warn_permeability_pct: Pct = 85.0
    abnormal_permeability_pct: Pct = 75.0
    min_recovery_pct: Pct = 70.0

    @model_validator(mode="after")
    def check_thresholds(self) -> "BaselineSpec":
        if self.abnormal_permeability_pct >= self.warn_permeability_pct:
            raise ValueError("异常相对渗透率阈值须低于预警阈值")
        return self


class TariffSpec(StrictModel):
    currency: Literal["CNY"] = "CNY"
    power_per_kwh: Num
    feed_per_m3: Num
    discharge_per_m3: Num


class LineCreate(StrictModel):
    line_id: CodeStr
    name: LabelStr
    nodes: Annotated[list[TopologyNode], Field(min_length=2, max_length=20)]
    edges: Annotated[list[tuple[CodeStr, CodeStr]], Field(min_length=1, max_length=40)]
    baseline: BaselineSpec
    tariff: TariffSpec

    @model_validator(mode="after")
    def validate_topology(self) -> "LineCreate":
        node_ids = [n.id for n in self.nodes]
        if len(set(node_ids)) != len(node_ids):
            raise ValueError("拓扑设备标识须唯一")
        node_set = set(node_ids)
        for src, dst in self.edges:
            if src == dst or src not in node_set or dst not in node_set:
                raise ValueError("无效拓扑连接")
        if self.baseline.device not in node_set:
            raise ValueError("基线设备不在拓扑节点中")
        return self


class ShiftCreate(StrictModel):
    shift_id: CodeStr
    line_id: CodeStr
    device: CodeStr
    status: Literal["running", "idle", "maintenance"]
    condition: CodeStr
    started_at: AwareDatetime
    ended_at: AwareDatetime
    feed_m3: Num
    product_m3: Num
    discharge_m3: Num
    power_kwh: Num
    consumables_cny: Num
    flux_lmh: Optional[Num] = None
    tmp_bar: Optional[Num] = None

    @model_validator(mode="after")
    def validate_shift_physics(self) -> "ShiftCreate":
        if self.ended_at <= self.started_at:
            raise ValueError("班次结束时间必须晚于开始时间")
        feed, prod, disc = dec(self.feed_m3), dec(self.product_m3), dec(self.discharge_m3)
        if abs(feed - prod - disc) > Decimal("0.001"):
            raise ValueError("班次进水与产水、排放不闭合（允许误差 0.001 m³）")
        if prod > 0 and self.status != "running":
            raise ValueError("停运或检修状态不能登记合格产水")
        if self.status == "running" and self.tmp_bar is not None and dec(self.tmp_bar) == 0:
            raise ValueError("运行班次跨膜压差必须大于零")
        return self


class AnomalyActionInput(StrictModel):
    revision: Annotated[StrictInt, Field(ge=1)]
    action_note: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=400)]


class AnomalyReviewInput(StrictModel):
    revision: Annotated[StrictInt, Field(ge=1)]
    passed: StrictBool
    review_note: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=400)]


def _evaluate_shift(payload: ShiftCreate, baseline: dict, tariff: dict) -> tuple[dict, tuple[str, list[str]] | None]:
    feed = dec(payload.feed_m3)
    prod = dec(payload.product_m3)
    disc = dec(payload.discharge_m3)
    power = dec(payload.power_kwh)
    cons = dec(payload.consumables_cny)

    cost = (
        dec(tariff["power_per_kwh"]) * power
        + dec(tariff["feed_per_m3"]) * feed
        + dec(tariff["discharge_per_m3"]) * disc
        + cons
    )
    recovery_pct = ratio(Decimal(100) * prod, feed)
    unit_cost = ratio(cost, prod)

    ref_ratio = dec(baseline["flux_lmh"]) / dec(baseline["tmp_bar"])
    perm_pct: float | None = None
    reason: str | None = None
    if payload.status != "running":
        reason = "设备未运行"
    elif payload.condition != baseline["condition"]:
        reason = "基线工况不符"
    elif payload.flux_lmh is None or payload.tmp_bar is None:
        reason = "通量或压差缺测"
    else:
        flux_d = dec(payload.flux_lmh)
        tmp_d = dec(payload.tmp_bar)
        if tmp_d == 0:
            raise ValueError("运行班次跨膜压差必须大于零")
        perm_pct = ratio(Decimal(100) * flux_d, tmp_d * ref_ratio)

    triggers: list[str] = []
    severity: str | None = None
    if perm_pct is not None:
        if perm_pct < baseline["abnormal_permeability_pct"]:
            severity = "ABNORMAL"
            triggers.append(
                f"相对渗透率 {perm_pct:.2f}% 低于异常界限 {baseline['abnormal_permeability_pct']}%"
            )
        elif perm_pct < baseline["warn_permeability_pct"]:
            severity = "WARNING"
            triggers.append(
                f"相对渗透率 {perm_pct:.2f}% 低于预警界限 {baseline['warn_permeability_pct']}%"
            )

    if payload.status == "running" and recovery_pct is not None and recovery_pct < baseline["min_recovery_pct"]:
        if severity is None:
            severity = "WARNING"
        triggers.append(f"班次回收率 {recovery_pct:.2f}% 低于下限 {baseline['min_recovery_pct']}%")

    metrics = {
        "direct_cost_cny": float(round(cost, 4)),
        "cost_per_product_m3": unit_cost,
        "water_recovery_pct": recovery_pct,
        "relative_permeability_pct": perm_pct,
        "unavailable_reason": reason,
    }
    anomaly = (severity, triggers) if severity is not None else None
    return metrics, anomaly


def _serialize_line(row) -> dict:
    topology = json.loads(row.topology_json)
    return {
        "line_id": row.line_id,
        "name": row.name,
        "nodes": topology["nodes"],
        "edges": topology["edges"],
        "baseline": json.loads(row.baseline_json),
        "tariff": json.loads(row.tariff_json),
        "created_by": row.created_by,
        "created_at": row.created_at,
    }


def _serialize_shift(row) -> dict:
    return {
        **json.loads(row.payload_json),
        **json.loads(row.metrics_json),
        "actor": row.actor,
        "created_at": row.created_at,
    }


def _serialize_anomaly(row) -> dict:
    return {
        "shift_id": row.shift_id,
        "line_id": row.line_id,
        "severity": row.severity,
        "status": row.status,
        "revision": row.revision,
        "triggers": json.loads(row.triggers_json),
        "history": json.loads(row.history_json),
        "updated_at": row.updated_at,
    }


@app.get("/api/lines")
def list_lines(actor: str = Depends(identity)):
    with storage.engine.connect() as conn:
        rows = conn.execute(text("SELECT * FROM water_lines ORDER BY created_at ASC, line_id ASC")).all()
    return [_serialize_line(r) for r in rows]


@app.post("/api/lines", status_code=201)
def create_line(payload: LineCreate, actor: str = Depends(identity)):
    require_roles(actor, "supervisor")
    created_at = now_iso()
    topology = {"nodes": [n.model_dump() for n in payload.nodes], "edges": [list(e) for e in payload.edges]}
    try:
        with storage.engine.begin() as conn:
            conn.execute(
                text(
                    "INSERT INTO water_lines (line_id, name, topology_json, baseline_json, tariff_json, created_by, created_at) "
                    "VALUES (:line_id, :name, :topology_json, :baseline_json, :tariff_json, :created_by, :created_at)"
                ),
                {
                    "line_id": payload.line_id,
                    "name": payload.name,
                    "topology_json": json.dumps(topology, ensure_ascii=False),
                    "baseline_json": json.dumps(payload.baseline.model_dump(), ensure_ascii=False),
                    "tariff_json": json.dumps(payload.tariff.model_dump(), ensure_ascii=False),
                    "created_by": actor,
                    "created_at": created_at,
                },
            )
            record_audit(conn, actor, "line.create", payload.line_id)
            row = conn.execute(text("SELECT * FROM water_lines WHERE line_id = :id"), {"id": payload.line_id}).one()
    except IntegrityError as exc:
        raise HTTPException(409, "制水线编号已存在") from exc
    return _serialize_line(row)


@app.get("/api/shifts")
def list_shifts(line_id: Optional[str] = Query(default=None), actor: str = Depends(identity)):
    with storage.engine.connect() as conn:
        if line_id:
            rows = conn.execute(
                text("SELECT * FROM water_shifts WHERE line_id = :line_id ORDER BY start_epoch ASC"),
                {"line_id": line_id},
            ).all()
        else:
            rows = conn.execute(text("SELECT * FROM water_shifts ORDER BY start_epoch ASC")).all()
    return [_serialize_shift(r) for r in rows]


@app.post("/api/shifts", status_code=201)
def create_shift(payload: ShiftCreate, actor: str = Depends(identity)):
    require_roles(actor, "operator", "supervisor")
    start_utc = payload.started_at.astimezone(timezone.utc)
    end_utc = payload.ended_at.astimezone(timezone.utc)
    start_epoch = int(start_utc.timestamp() * 1000)
    end_epoch = int(end_utc.timestamp() * 1000)
    created_at = now_iso()

    try:
        with storage.engine.begin() as conn:
            if storage.engine.dialect.name == "sqlite":
                conn.exec_driver_sql("BEGIN IMMEDIATE")
                line = conn.execute(
                    text("SELECT * FROM water_lines WHERE line_id = :id"),
                    {"id": payload.line_id},
                ).first()
            else:
                line = conn.execute(
                    text("SELECT * FROM water_lines WHERE line_id = :id FOR UPDATE"),
                    {"id": payload.line_id},
                ).first()

            if line is None:
                raise HTTPException(404, "制水线不存在")

            baseline = json.loads(line.baseline_json)
            tariff = json.loads(line.tariff_json)
            if payload.device != baseline["device"]:
                raise HTTPException(422, "班次设备必须与该制水线基线设备一致")

            dup = conn.execute(
                text("SELECT shift_id FROM water_shifts WHERE shift_id = :sid"),
                {"sid": payload.shift_id},
            ).first()
            if dup is not None:
                raise HTTPException(409, "班次编号已存在")

            overlap = conn.execute(
                text(
                    "SELECT shift_id FROM water_shifts "
                    "WHERE line_id = :lid AND start_epoch < :end_ep AND end_epoch > :start_ep LIMIT 1"
                ),
                {"lid": payload.line_id, "start_ep": start_epoch, "end_ep": end_epoch},
            ).first()
            if overlap is not None:
                raise HTTPException(409, f"与既有班次 {overlap.shift_id} 时间段重叠")

            metrics, anomaly_info = _evaluate_shift(payload, baseline, tariff)
            raw_payload = payload.model_dump(mode="json")

            conn.execute(
                text(
                    "INSERT INTO water_shifts "
                    "(shift_id, line_id, device, status, condition, started_at, ended_at, start_epoch, end_epoch, payload_json, metrics_json, actor, created_at) "
                    "VALUES (:shift_id, :line_id, :device, :status, :condition, :started_at, :ended_at, :start_epoch, :end_epoch, :payload_json, :metrics_json, :actor, :created_at)"
                ),
                {
                    "shift_id": payload.shift_id,
                    "line_id": payload.line_id,
                    "device": payload.device,
                    "status": payload.status,
                    "condition": payload.condition,
                    "started_at": raw_payload["started_at"],
                    "ended_at": raw_payload["ended_at"],
                    "start_epoch": start_epoch,
                    "end_epoch": end_epoch,
                    "payload_json": json.dumps(raw_payload, ensure_ascii=False),
                    "metrics_json": json.dumps(metrics, ensure_ascii=False),
                    "actor": actor,
                    "created_at": created_at,
                },
            )
            record_audit(conn, actor, "shift.create", payload.shift_id)

            anomaly_out = None
            if anomaly_info is not None:
                severity, triggers = anomaly_info
                history = [{"at": created_at, "actor": actor, "event": "OPENED", "note": "；".join(triggers)}]
                conn.execute(
                    text(
                        "INSERT INTO water_anomalies "
                        "(shift_id, line_id, severity, status, revision, triggers_json, history_json, updated_at) "
                        "VALUES (:shift_id, :line_id, :severity, :status, :revision, :triggers_json, :history_json, :updated_at)"
                    ),
                    {
                        "shift_id": payload.shift_id,
                        "line_id": payload.line_id,
                        "severity": severity,
                        "status": "OPEN",
                        "revision": 1,
                        "triggers_json": json.dumps(triggers, ensure_ascii=False),
                        "history_json": json.dumps(history, ensure_ascii=False),
                        "updated_at": created_at,
                    },
                )
                record_audit(conn, actor, "anomaly.open", payload.shift_id)
                anom_row = conn.execute(
                    text("SELECT * FROM water_anomalies WHERE shift_id = :sid"),
                    {"sid": payload.shift_id},
                ).one()
                anomaly_out = _serialize_anomaly(anom_row)

            shift_row = conn.execute(
                text("SELECT * FROM water_shifts WHERE shift_id = :sid"),
                {"sid": payload.shift_id},
            ).one()
    except IntegrityError as exc:
        raise HTTPException(409, "班次编号已存在或并发冲突") from exc

    res = _serialize_shift(shift_row)
    res["anomaly"] = anomaly_out
    return res


@app.get("/api/lines/{line_id}/summary")
def line_summary(line_id: str, actor: str = Depends(identity)):
    with storage.engine.connect() as conn:
        line = conn.execute(text("SELECT * FROM water_lines WHERE line_id = :id"), {"id": line_id}).first()
        if line is None:
            raise HTTPException(404, "制水线不存在")
        rows = conn.execute(
            text("SELECT * FROM water_shifts WHERE line_id = :id ORDER BY start_epoch ASC"),
            {"id": line_id},
        ).all()

    feed_total = prod_total = disc_total = cost_total = Decimal("0")
    shifts_out = []
    trend_series = []
    for r in rows:
        item = _serialize_shift(r)
        shifts_out.append(item)
        feed_total += dec(item["feed_m3"])
        prod_total += dec(item["product_m3"])
        disc_total += dec(item["discharge_m3"])
        cost_total += dec(item["direct_cost_cny"])
        trend_series.append(
            {
                "shift_id": item["shift_id"],
                "started_at": item["started_at"],
                "status": item["status"],
                "condition": item["condition"],
                "water_recovery_pct": item["water_recovery_pct"],
                "relative_permeability_pct": item["relative_permeability_pct"],
                "cost_per_product_m3": item["cost_per_product_m3"],
                "unavailable_reason": item["unavailable_reason"],
            }
        )

    return {
        "line": _serialize_line(line),
        "shift_count": len(shifts_out),
        "totals": {
            "feed_m3": float(feed_total),
            "product_m3": float(prod_total),
            "discharge_m3": float(disc_total),
            "direct_cost_cny": float(round(cost_total, 4)),
            "water_recovery_pct": ratio(Decimal(100) * prod_total, feed_total),
            "cost_per_product_m3": ratio(cost_total, prod_total),
        },
        "trend_series": trend_series,
        "shifts": shifts_out,
    }


@app.get("/api/anomalies")
def list_anomalies(line_id: Optional[str] = Query(default=None), actor: str = Depends(identity)):
    with storage.engine.connect() as conn:
        if line_id:
            rows = conn.execute(
                text("SELECT * FROM water_anomalies WHERE line_id = :lid ORDER BY updated_at DESC"),
                {"lid": line_id},
            ).all()
        else:
            rows = conn.execute(text("SELECT * FROM water_anomalies ORDER BY updated_at DESC")).all()
    return [_serialize_anomaly(r) for r in rows]


@app.post("/api/anomalies/{shift_id}/action")
def record_anomaly_action(shift_id: str, payload: AnomalyActionInput, actor: str = Depends(identity)):
    require_roles(actor, "operator", "supervisor")
    ts = now_iso()
    with storage.engine.begin() as conn:
        row = conn.execute(text("SELECT * FROM water_anomalies WHERE shift_id = :sid"), {"sid": shift_id}).first()
        if row is None:
            raise HTTPException(404, "异常单不存在")
        if row.status not in ("OPEN", "RETURNED"):
            raise HTTPException(409, "仅待处置或退回重整状态可提交处置措施")
        if row.revision != payload.revision:
            raise HTTPException(409, "异常单版本已更新，请刷新后重试")
        history = json.loads(row.history_json)
        history.append({"at": ts, "actor": actor, "event": "ACTION_TAKEN", "note": payload.action_note})
        updated = conn.execute(
            text(
                "UPDATE water_anomalies SET status = 'ACTION_TAKEN', revision = :next_rev, "
                "history_json = :hist, updated_at = :ts "
                "WHERE shift_id = :sid AND revision = :rev"
            ),
            {
                "next_rev": row.revision + 1,
                "hist": json.dumps(history, ensure_ascii=False),
                "ts": ts,
                "sid": shift_id,
                "rev": payload.revision,
            },
        )
        if updated.rowcount != 1:
            raise HTTPException(409, "异常单并发更新冲突，请刷新后重试")
        record_audit(conn, actor, "anomaly.action", shift_id)
        fresh = conn.execute(text("SELECT * FROM water_anomalies WHERE shift_id = :sid"), {"sid": shift_id}).one()
    return _serialize_anomaly(fresh)


@app.post("/api/anomalies/{shift_id}/review")
def review_anomaly(shift_id: str, payload: AnomalyReviewInput, actor: str = Depends(identity)):
    require_roles(actor, "reviewer", "supervisor")
    ts = now_iso()
    with storage.engine.begin() as conn:
        row = conn.execute(text("SELECT * FROM water_anomalies WHERE shift_id = :sid"), {"sid": shift_id}).first()
        if row is None:
            raise HTTPException(404, "异常单不存在")
        if row.status != "ACTION_TAKEN":
            raise HTTPException(409, "仅已提交处置措施的异常单可执行复核")
        if row.revision != payload.revision:
            raise HTTPException(409, "异常单版本已更新，请刷新后重试")
        next_status = "VERIFIED" if payload.passed else "RETURNED"
        history = json.loads(row.history_json)
        history.append({"at": ts, "actor": actor, "event": next_status, "note": payload.review_note})
        updated = conn.execute(
            text(
                "UPDATE water_anomalies SET status = :st, revision = :next_rev, "
                "history_json = :hist, updated_at = :ts "
                "WHERE shift_id = :sid AND revision = :rev"
            ),
            {
                "st": next_status,
                "next_rev": row.revision + 1,
                "hist": json.dumps(history, ensure_ascii=False),
                "ts": ts,
                "sid": shift_id,
                "rev": payload.revision,
            },
        )
        if updated.rowcount != 1:
            raise HTTPException(409, "异常单并发更新冲突，请刷新后重试")
        record_audit(conn, actor, f"anomaly.{next_status.lower()}", shift_id)
        fresh = conn.execute(text("SELECT * FROM water_anomalies WHERE shift_id = :sid"), {"sid": shift_id}).one()
    return _serialize_anomaly(fresh)


@app.get("/api/audit")
def list_audit(actor: str = Depends(identity)):
    require_roles(actor, "reviewer", "supervisor")
    with storage.engine.connect() as conn:
        rows = conn.execute(text("SELECT * FROM water_audit ORDER BY occurred_at DESC LIMIT 200")).all()
    return [
        {
            "id": r.id,
            "occurred_at": r.occurred_at,
            "actor": r.actor,
            "action": r.action,
            "subject": r.subject,
        }
        for r in rows
    ]
