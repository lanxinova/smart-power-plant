"""Alarm reconstruction from the same deterministic stream, with durable acknowledgements."""
from contextlib import closing
from dataclasses import dataclass
from functools import lru_cache
import sqlite3
import time

from fastapi import Depends, HTTPException
from .telemetry import PERIOD, POINTS, Scenario, sample, timestamp, visible


@dataclass(frozen=True)
class Rule:
    point: str
    title: str
    relation: str
    limit: float | None
    severity: str

    def trips(self, reading):
        if self.limit is None:
            return reading["quality"] == "FAULT"
        value = reading["value"]
        return value is not None and (value > self.limit if self.relation == ">" else value < self.limit)


RULES = (
    Rule("P01.CP01.VIB", "循环泵振动高", ">", 6, "重要"),
    Rule("P01.CP01.F", "循环水流量低", "<", 50000, "重要"),
    Rule("P01.CU01.PCOND", "凝汽器背压高", ">", 9, "紧急"),
    Rule("P01.GT01.P", "燃机功率信号中断", "FAULT", None, "重要"),
    Rule("P01.BUS01.P", "全厂出力汇总失效", "FAULT", None, "重要"),
)


@lru_cache(maxsize=32)
def cycle(start, scenario):
    events, open_events = [], {}
    for stamp in range(start, start + 600, PERIOD):
        values = sample(stamp, scenario)
        for rule in RULES:
            key = rule.point
            value = values[key]
            if rule.trips(value):
                if key not in open_events:
                    event = {"id": f"{scenario.value}-{stamp}-{key}", "point": key,
                             "title": rule.title, "severity": rule.severity, "start": stamp,
                             "first": value["value"], "unit": POINTS[key].unit, "clear": None,
                             "condition": "FAULT" if rule.limit is None else f"{rule.relation} {rule.limit}"}
                    open_events[key] = event
                    events.append(event)
            elif key in open_events:
                open_events.pop(key)["clear"] = stamp
    return events


def events(now, scenario, modules):
    allowed = visible(modules)
    result = []
    current = now - now % 600
    for start in (current, current - 600):
        related = []
        for event in cycle(start, scenario):
            if event["point"] not in allowed or event["start"] > now:
                continue
            recovered = event["clear"] is not None and event["clear"] <= now
            result.append({**event, "start": timestamp(event["start"]),
                           "clear": timestamp(event["clear"]) if recovered else None,
                           "related": list(related)})
            related.append(event["title"])
    return result


def attach(app, config, current):
    database = config.get("alarm_database", "plant-alarms.sqlite3")

    def connect():
        db = sqlite3.connect(database, timeout=4)
        db.execute("CREATE TABLE IF NOT EXISTS acks (event TEXT PRIMARY KEY, actor TEXT NOT NULL, at INTEGER NOT NULL)")
        return db

    @app.get("/api/alarms")
    def alarms(scenario: Scenario = Scenario.cooling, name=Depends(current)):
        now = int(time.time())
        rows = events(now, scenario, config["users"][name]["modules"])
        with closing(connect()) as db:
            for row in rows:
                ack = db.execute("SELECT actor,at FROM acks WHERE event=?", (row["id"],)).fetchone()
                row["ack"] = {"by": ack[0], "at": timestamp(ack[1])} if ack else None
        return {"utc": timestamp(now), "events": rows}

    @app.post("/api/alarms/{event_id}/ack")
    def acknowledge(event_id: str, scenario: Scenario, name=Depends(current)):
        user = config["users"][name]
        if user["role"] != "operator":
            raise HTTPException(403, "仅运行员可确认")
        now = int(time.time())
        if event_id not in {r["id"] for r in events(now, scenario, user["modules"])}:
            raise HTTPException(404, "无此事件或已移出当前演练窗口")
        with closing(connect()) as db, db:
            db.execute("INSERT OR IGNORE INTO acks VALUES (?,?,?)", (event_id, name, now))
            actor, at = db.execute("SELECT actor,at FROM acks WHERE event=?", (event_id,)).fetchone()
        return {"by": actor, "at": timestamp(at)}
