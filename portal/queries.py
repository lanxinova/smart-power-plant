"""Local character n-gram nearest-neighbour retrieval with a bounded metric grammar."""
from collections import Counter
import math
import re
import time

from fastapi import Depends, HTTPException
from pydantic import BaseModel, Field
from .telemetry import PERIOD, POINTS, Scenario, visible, window

ALIASES = {
    "P01.CU01.P": ("煤机负荷", "燃煤出力", "煤电功率", "煤机发电功率"),
    "P01.CU01.F": ("每小时用煤", "给煤量", "燃煤流量", "煤流量"),
    "P01.CU01.O2": ("氧量", "烟气含氧量", "烟气氧气含量"),
    "P01.CU01.PCOND": ("凝汽器压力", "背压"),
    "P01.GT01.P": ("燃机功率", "燃气轮机出力", "燃气轮机功率", "燃机发电功率"),
    "P01.ST01.P": ("汽轮机功率", "汽机功率", "汽轮机出力"),
    "P01.MS01.F": ("燃气流量", "天然气流量", "小时用气量"),
    "P01.CP01.VIB": ("泵振动", "水泵振动", "循环水泵振动"),
    "P01.CP01.F": ("水泵流量", "循环泵流量"),
    "P01.CEMS01.SO2": ("二氧化硫浓度", "SO2浓度", "二氧化硫", "烟气SO2"),
    "P01.RO01.F": ("制水流量", "反渗透流量", "产水流量"),
    "P01.DM01.COND": ("电导率", "水电导率"),
    "P01.BUS01.P": ("全厂出力", "总负荷", "全厂总功率", "全厂总出力", "全厂发电功率", "全厂总负荷"),
}
STATS = {"平均": "平均", "均值": "平均", "最高": "最大", "最大": "最大", "峰值": "最大",
         "最低": "最小", "最小": "最小", "趋势": "变化", "变化": "变化"}
REFUSAL = "仅支持一个授权测点的当前值或近五分钟统计，请明确指标。"


def features(text):
    return Counter(text[i:i+n] for n in (1, 2) for i in range(len(text)-n+1))


def norm(row):
    return math.sqrt(sum(v*v for v in row.values())) or 1


EXACT = {label.upper().replace(" ", ""): key for key, labels in ALIASES.items()
         for label in (*labels, POINTS[key].name, key)}
INDEX = [(key, features(label)) for label, key in EXACT.items() if not label.startswith("P01.")]


def parse(question):
    q = re.sub(r"[，。？?！!、\s]", "", question.upper())
    stats = {v for k, v in STATS.items() if k in q}
    if len(stats) > 1 or re.search(r"调高|调低|提高|降低|设置|调节|控制|指令|启动|停止|调整|关闭|开启|关机|设定|修改|跳闸|开机|预测|原因|明天|昨天|昨日|上周|今天|小时内|分钟后|未来|如何|为什么|建议|比较|分别|以及", q):
        raise HTTPException(422, REFUSAL)
    q = re.sub(r"(最近|过去|近|前)?[5五]分钟", "", q)
    if re.search("分钟|小时|日期|天|周|月", q.replace("每小时用煤","").replace("小时用气量","").replace("天然气","")):
        raise HTTPException(422, REFUSAL)
    q = re.sub(r"帮我|查询|请问|请查|查看|看看|现在|目前|当前|最新|实时|一下|是多少|多少|怎么样|情况|的|值$|吗$|呢$", "", q)
    for word in STATS:
        q = q.replace(word, "")
    q = q.rstrip("值是")
    if q in EXACT:
        return EXACT[q], next(iter(stats), "当前")
    if q.startswith("P01.") or any(c.isdigit() for c in q.replace("SO2", "")):
        raise HTTPException(422, REFUSAL)
    query = features(q)
    candidates = Counter()
    for key, row in INDEX:
        score = sum(n*row[k] for k,n in query.items()) / (norm(query)*norm(row))
        candidates[key] = max(candidates[key], score)
    (key, best), (_, second) = candidates.most_common(2)
    if best < .82 or best-second < .09:
        raise HTTPException(422, REFUSAL)
    return key, next(iter(stats), "当前")


class Question(BaseModel):
    question: str = Field(min_length=1, max_length=120)
    scenario: Scenario = Scenario.normal


def answer(body, modules, epoch):
    key, stat = parse(body.question)
    if key not in visible(modules):
        raise HTTPException(422, REFUSAL)
    count = 1 if stat == "当前" else 60
    frames = window(modules, epoch, count, body.scenario)["frames"]
    measurements = [f["values"][key]["value"] for f in frames]
    valid = [v for v in measurements if v is not None]
    value = None
    if valid:
        if stat == "变化":
            if measurements[0] is not None and measurements[-1] is not None:
                value = measurements[-1] - measurements[0]
        else:
            aggregate = {"平均": lambda x: sum(x)/len(x), "最大": max, "最小": min, "当前": max}
            value = aggregate[stat](valid)
    point = POINTS[key]
    return {"point": key, "name": point.name, "source": point.source, "unit": point.unit,
            "stat": stat, "from": frames[0]["utc"], "to": frames[-1]["utc"], "scenario": body.scenario,
            "valid": len(valid), "count": count, "value": round(value, 4) if value is not None else None}


def attach(app, users, current):
    @app.post("/api/ask")
    async def ask(body: Question, name=Depends(current)):
        now = int(time.time())
        return answer(body, users[name]["modules"], now-now % PERIOD)
