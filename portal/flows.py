"""Operator-initiated, repeatable transfer within the pinned demo stack."""
import asyncio
from contextlib import AsyncExitStack
import logging
import math
from uuid import uuid5, NAMESPACE_URL

import httpx
from fastapi import Depends, HTTPException
from pydantic import BaseModel, ConfigDict, Field

from .catalog import MODULES, login, payload

SCOPE = {"coal": ("quality", "yard", "efficiency"), "gas": ("metering", "turbine")}
DECLARATION = {"offset_minutes": 480, "time_evidence": "演练台账 UTC+08:00"}
MAPPING = {"unit_code": "U-01", "bunker_window_from": "2026-12-01T00:00:00Z",
           "bunker_window_to": "2026-12-01T06:00:00Z",
           "mapping_basis": "operator_declared_bunker_delivery",
           "mapping_evidence": "模拟交接单 OUT-1 供 U-01"}
log = logging.getLogger("uvicorn.error")


class Inputs(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, allow_inf_nan=False)
    load: float = Field(default=560, ge=400, le=600)
    gt: float = Field(default=265, ge=50, le=298)
    st: float = Field(default=120, ge=0, le=130)


def require(condition):
    if not condition:
        raise ValueError("unexpected evidence identity")


def number(value, maximum):
    require(type(value) in (float, int) and math.isfinite(value) and 0 < value <= maximum)
    return value


async def save(client, endpoint, identity, data):
    # The same source ID must not be reaccepted with different content on retry.
    request_id = str(uuid5(NAMESPACE_URL, "plant-demo/v1/" + identity))
    result = payload(await client.post("/api/integration/" + endpoint,
                                       json={**data, "request_id": request_id}))
    require(result["request_id"] == request_id)
    return result


async def coal(clients, inputs):
    yard = payload(await clients["yard"].post("/api/stock-out/1/accounting-evidence", json=DECLARATION))
    require((yard["stockout_no"], yard["source_instance"]) == ("OUT-1", "demo-yard"))
    require([(r["stockin_id"], r["stockin_no"]) for r in yard["fifo"]] == [("1", "IN-1"), ("2", "IN-2")])
    labs = []
    for i in ("1", "2"):
        lab = payload(await clients["quality"].post(f"/api/tests/{i}/energy-measurement", json=DECLARATION))
        m = lab["measurement"]
        require((m["source_instance"], m["test_id"], m["batch_id"]) == ("demo-lab", i, i))
        labs.append(lab)
    engine = clients["efficiency"]
    record = await save(engine, "yard-consumption-evidences", "demo-yard/OUT-1",
                        {"yard_accounting": yard, "unit_mapping": MAPPING})
    require(record["accounting_sha256"] == yard["content_sha256"])
    links = []
    for batch, lab in zip(yard["fifo"], labs, strict=True):
        i = batch["stockin_id"]
        saved = await save(engine, "coal-quality-measurements", "demo-lab/" + i, lab)
        require(saved["measurement"] == lab["measurement"])
        links.append({"yard_stockin_id": i, "yard_stockin_no": batch["stockin_no"],
                      "measurement_evidence_id": saved["id"],
                      "batch_mapping_evidence": f"仿真入场单 IN-{i} 对应 Q-{i}"})
    conditions = dict(ts="2026-12-01T02:00:00Z", load_mw=inputs.load, main_steam_temp=538,
                      main_steam_press=16.7, reheat_steam_temp=538, feedwater_temp=275,
                      flue_gas_temp=125, flue_o2=3.6, fly_ash_carbon=2.5, slag_carbon=5,
                      condenser_vacuum=4.8, ambient_temp=20, coal_flow_tph=240, aux_power_mw=30)
    result = payload(await engine.post("/api/integration/coal-quality-preview/from-stockout", json={
        "consumption_evidence_id": record["id"], "batch_measurements": links, "conditions": conditions}))
    require(result["consumption_lineage"]["accounting_sha256"] == yard["content_sha256"]
            and result["is_direct_furnace_metering"] is False and result["unit_code"] == "U-01")
    return {"digest": yard["content_sha256"], "source": "OUT-1 → IN-1 / IN-2 → U-01",
            "ids": [record["id"]] + [x["measurement_evidence_id"] for x in links],
            "metrics": {"加权热值 · kJ/kg": number(result["coal_lhv_kj_kg"], 50000),
                        "净效率 · %": number(result["efficiency"]["net_eff"], 100),
                        "供电煤耗 · g/kWh": number(result["efficiency"]["net_coal_rate"], 2000)}}


async def gas(clients, inputs):
    lineage = payload(await clients["metering"].get("/api/integration/fuel-lineage/export", params={
        "metering_reading_id": 1, "gc_reading_id": 1, "operator_timezone": "Asia/Shanghai",
        "time_evidence": "仿真计量与色谱时标均为 UTC", "max_time_gap_minutes": 30}))
    require(lineage["station_code"] == "MS-01" and lineage["gc_analyzer_code"] == "GC-01"
            and lineage["metering_reading_id"] == lineage["gc_reading_id"] == 1)
    result = payload(await clients["turbine"].post("/api/v1/integration/fuel-lineage/preview", json={
        "gas_turbine_code": "GT-01", "measured_gt_power_mw": inputs.gt,
        "measured_st_power_mw": inputs.st, "ambient_temp_c": 25, "ambient_pressure_kpa": 100.8,
        "relative_humidity": .65, "lineage": lineage}))
    require(result["digest_verified"] is True and result["content_sha256"] == lineage["content_sha256"])
    cc = result["combined_cycle_preview"]
    return {"digest": lineage["content_sha256"], "source": "MS-01 + GC-01 → GT-01 → CC-01",
            "ids": [1, 1], "warnings": result["warnings"],
            "metrics": {"修正出力 · MW": number(result["iso_2314_preview"]["corrected_power_mw"], 500),
                        "联合循环出力 · MW": number(cc["cc_total_power_mw"], 428),
                        "联合循环效率 · %": round(100 * number(cc["cc_efficiency"], 1), 3)}}


async def transfer(kind, inputs, services, transport):
    clients = {}
    async with AsyncExitStack() as stack:
        for key in SCOPE[kind]:
            service = services[key]
            if key in ("quality", "efficiency"):
                service = dict(service, username="plant_flow", password=service["flow_password"])
            client = await stack.enter_async_context(httpx.AsyncClient(
                base_url=service["url"], trust_env=False, transport=transport, timeout=7))
            await login(client, MODULES[key], service)
            clients[key] = client
        return await (coal if kind == "coal" else gas)(clients, inputs)


def attach(app, config, current, transport):
    lock = asyncio.Lock()

    @app.post("/api/flows/{kind}")
    async def run(kind: str, inputs: Inputs, name=Depends(current)):
        user = config["users"][name]
        if kind not in SCOPE or user["role"] != "operator" or not set(SCOPE[kind]) <= set(user["modules"]):
            raise HTTPException(403, "未获该条线试算权限")
        if not config.get("demo_flows"):
            raise HTTPException(503, "未启用演练数据流转")
        if lock.locked():
            raise HTTPException(409, "已有试算在运行")
        async with lock:
            try:
                result = await asyncio.wait_for(transfer(kind, inputs, config["services"], transport), 30)
            except (httpx.HTTPError, TimeoutError, TypeError, KeyError, ValueError, OverflowError) as error:
                log.warning("flow=%s actor=%s failure=%s", kind, name, type(error).__name__)
                raise HTTPException(502, "上游读取、证据校验或试算失败，请检查服务及演练样本") from None
            log.info("flow=%s actor=%s digest=%s", kind, name, result["digest"])
            return result
