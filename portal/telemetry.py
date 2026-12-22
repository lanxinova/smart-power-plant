"""Five-second, seekable demonstration stream. No field network or control writes."""
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from enum import Enum
import math
import time

from fastapi import Depends, HTTPException, Query

PERIOD = 5
SCHEMA = "plant-points/v1"


class Scenario(str, Enum):
    normal = "normal"
    cooling = "cooling"
    loss = "loss"


@dataclass(frozen=True)
class Point:
    module: str
    name: str
    unit: str
    low: float
    high: float
    source: str = "DCS-SIM"


POINTS = {
    "P01.CU01.P": Point("efficiency", "燃煤机组负荷", "MW", 0, 600),
    "P01.CU01.F": Point("efficiency", "给煤流量", "t/h", 0, 400),
    "P01.CU01.O2": Point("efficiency", "烟气氧量", "%", 0, 21),
    "P01.CU01.PCOND": Point("efficiency", "凝汽器背压", "kPa", 0, 30),
    "P01.GT01.P": Point("turbine", "燃机出力", "MW", 0, 298),
    "P01.ST01.P": Point("turbine", "汽机出力", "MW", 0, 130),
    "P01.MS01.F": Point("metering", "天然气标况流量", "Nm³/h", 0, 120000),
    "P01.CP01.VIB": Point("equipment", "循环泵振动", "mm/s", 0, 30),
    "P01.CP01.F": Point("equipment", "循环水流量", "m³/h", 0, 100000),
    "P01.CEMS01.SO2": Point("emission", "烟气 SO₂ 折算浓度", "mg/Nm³", 0, 500),
    "P01.RO01.F": Point("water", "反渗透产水流量", "m³/h", 0, 1000),
    "P01.DM01.COND": Point("chemistry", "除盐水电导率", "µS/cm", 0, 10),
    "P01.BUS01.P": Point("efficiency", "全厂毛出力", "MW", 0, 1028, "SIS-SIM"),
}
POWER = ("P01.CU01.P", "P01.GT01.P", "P01.ST01.P")


def timestamp(epoch):
    return datetime.fromtimestamp(epoch, timezone.utc).isoformat().replace("+00:00", "Z")


def visible(modules):
    return {k: v for k, v in POINTS.items() if v.module in modules
            and (k != "P01.BUS01.P" or "turbine" in modules)}


def sample(epoch, scenario=Scenario.normal):
    if not isinstance(epoch, int) or epoch % PERIOD or epoch < 0:
        raise ValueError("unaligned UTC timestamp")
    scenario = Scenario(scenario)
    t = epoch // PERIOD
    # A repeatable ten-minute exercise, with staged onset and recovery.
    phase = t % 120
    incident = scenario == Scenario.cooling
    pump = incident and 20 <= phase < 86
    flow = incident and 24 <= phase < 90
    condenser = incident and 30 <= phase < 96
    coal = round(495 + 32 * math.sin(t / 14) + 4 * math.sin(t / 3) - 39 * condenser, 2)
    gas = round(206 + 18 * math.sin(t / 11) + 3 * math.cos(t / 3), 2)
    steam = round(gas * .432 + 1.1 * math.sin(t / 9), 2)
    values = {
        "P01.CU01.P": coal, "P01.CU01.F": round(coal * (.421 + .03 * condenser), 2),
        "P01.CU01.O2": round(3.7 + .34 * math.sin(t / 6), 2),
        "P01.CU01.PCOND": round(5.1 + .25 * math.sin(t / 5) + 5.8 * condenser, 2),
        "P01.GT01.P": gas, "P01.ST01.P": steam,
        "P01.MS01.F": round(gas * 3600 / (.372 * 35.88), 2),
        "P01.CP01.VIB": round(1.8 + .25 * math.sin(t / 3) + 6.3 * pump, 2),
        "P01.CP01.F": round(62000 + 800 * math.sin(t / 8) - 22000 * flow, 2),
        "P01.CEMS01.SO2": round(17 + 4 * math.cos(t / 8), 2),
        "P01.RO01.F": round(115 + 3 * math.sin(t / 8), 2),
        "P01.DM01.COND": round(.106 + .007 * math.cos(t / 9), 3),
        "P01.BUS01.P": round(coal + gas + steam, 2),
    }
    if scenario == Scenario.loss and 20 <= phase < 80:
        for key in ("P01.GT01.P", "P01.BUS01.P"):
            values[key] = None
    return {key: {"value": val, "quality": "VALID" if val is not None else "FAULT"}
            for key, val in values.items()}


def window(modules, end, count, scenario):
    spec = visible(modules)
    if not spec:
        raise HTTPException(403, "未分配运行测点")
    frames = []
    for stamp in range(end - PERIOD * (count - 1), end + 1, PERIOD):
        points = sample(stamp, scenario)
        frames.append({"utc": timestamp(stamp), "epoch": stamp,
                       "values": {k: points[k] for k in spec}})
    return {"schema": SCHEMA, "period": PERIOD, "scenario": scenario,
            "points": {k: {**asdict(v), "asset": k.rsplit(".", 1)[0]} for k, v in spec.items()},
            "frames": frames}


def attach(app, users, current):
    @app.get("/api/telemetry")
    async def telemetry(name=Depends(current), scenario: Scenario = Scenario.normal,
                        count: int = Query(60, ge=1, le=120),
                        end: int | None = Query(None, ge=600, le=4102444800)):
        now = int(time.time())
        if end is not None and (end > now or end % PERIOD):
            raise HTTPException(422, "回放时刻须在过去，按五秒对齐")
        result = window(users[name]["modules"], end or now - now % PERIOD, count, scenario)
        result["replay"] = end is not None
        return result
