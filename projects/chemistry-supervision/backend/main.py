import json
import os
import secrets
from contextlib import asynccontextmanager
from datetime import date, datetime, timezone, timedelta
from math import isfinite
from typing import Annotated, Literal
from uuid import uuid4

from fastapi import Depends, FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from pydantic import (
    AwareDatetime,
    BaseModel,
    ConfigDict,
    Field,
    FiniteFloat,
    StringConstraints,
    model_validator,
)
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
import storage


@asynccontextmanager
async def lifespan(app):
    storage.migrate(storage.engine)
    yield


app = FastAPI(title="离线化学监督工作台", lifespan=lifespan)
security = HTTPBasic()
roles = ("viewer", "analyst", "reviewer", "supervisor")
hours = {1: 72, 2: 24, 3: 4}
Name = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=80)
]
Number = Annotated[FiniteFloat, Field(strict=True)]


@app.exception_handler(RequestValidationError)
async def invalid(request, exc):
    return JSONResponse(
        status_code=422,
        content={"detail": [{"loc": e["loc"], "msg": e["msg"]} for e in exc.errors()]},
    )


def identity(credentials: HTTPBasicCredentials = Depends(security)):
    role = credentials.username
    if role in roles:
        password = os.getenv("CHEM_" + role.upper() + "_PASSWORD")
        if not password and os.getenv("CHEM_DEMO") == "1":
            password = role + "-demo"
        if password and secrets.compare_digest(
            password.encode(), credentials.password.encode()
        ):
            return role
    raise HTTPException(401, "身份验证失败", headers={"WWW-Authenticate": "Basic"})


def allowed(actor, *permitted):
    if actor not in permitted:
        raise HTTPException(403, "当前角色无此权限")


class Input(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Scope(Input):
    medium: Literal["water", "steam", "oil"]
    point: Name
    indicator: Name
    unit: Literal["mg/L", "µg/L", "µS/cm", "pH", "mg/kg", "%"]
    condition: Name
    basis: Literal["reading", "deviation"] = "reading"

    def key(self):
        return json.dumps(
            [getattr(self, k) for k in Scope.model_fields], ensure_ascii=False
        )


class Rule(Scope):
    version: Annotated[int, Field(strict=True, ge=1)]
    effective_from: date
    operator: Literal["gt", "ge", "lt", "le", "outside"]
    standard_limit: Number
    warning_limit: Number
    abnormal_limit: Number
    lower_standard: Number | None = None
    lower_warning: Number | None = None
    lower_abnormal: Number | None = None
    level: Literal[1, 2, 3]
    source: Name
    clause: Name

    @model_validator(mode="after")
    def bands(self):
        bounds = (self.standard_limit, self.warning_limit, self.abnormal_limit)
        lowers = (self.lower_abnormal, self.lower_warning, self.lower_standard)
        if self.operator in ("lt", "le"):
            bounds = tuple(reversed(bounds))
        if not bounds[0] < bounds[1] < bounds[2]:
            raise ValueError("标准、预警和异常界限顺序错误")
        if self.operator == "outside":
            if (
                None in lowers
                or not lowers[0] < lowers[1] < lowers[2] < self.standard_limit
            ):
                raise ValueError("双侧下限顺序错误")
        elif any(v is not None for v in lowers):
            raise ValueError("单侧规则只能设置一侧界限")
        return self


class Sample(Scope):
    sample_no: Annotated[str, StringConstraints(pattern=r"^[A-Za-z0-9_.-]{1,80}$")]
    sampled_at: AwareDatetime
    method: Name
    value: Number
    instrument_id: Name | None = None
    instrument_value: Number | None = None

    @model_validator(mode="after")
    def paired(self):
        if self.sample_no in (".", ".."):
            raise ValueError("样品编号不能使用路径标记")
        if self.basis == "deviation":
            if (
                self.instrument_id is None
                or self.instrument_value is None
                or not isfinite(abs(self.value - self.instrument_value))
            ):
                raise ValueError("比对需要有效的配对仪表读数及标识")
        elif self.instrument_id is not None or self.instrument_value is not None:
            raise ValueError("仪表比对请选择 deviation")
        return self


def utc():
    return datetime.now(timezone.utc)


def audit(c, actor, action, subject):
    c.execute(
        text("INSERT INTO chem_audit VALUES (:id,:at,:actor,:action,:subject)"),
        dict(
            id=str(uuid4()),
            at=utc().isoformat(),
            actor=actor,
            action=action,
            subject=subject,
        ),
    )


@app.get("/api/me")
def me(actor=Depends(identity)):
    return {"username": actor, "role": actor}


@app.get("/api/audit")
def audits(actor=Depends(identity)):
    allowed(actor, "supervisor")
    with storage.engine.connect() as c:
        return list(
            c.execute(
                text("SELECT * FROM chem_audit ORDER BY occurred_at DESC")
            ).mappings()
        )


@app.post("/api/rules", status_code=201)
def add_rule(rule: Rule, actor=Depends(identity)):
    allowed(actor, "supervisor")
    payload = dict(id=str(uuid4()), **rule.model_dump(mode="json"))
    try:
        with storage.engine.begin() as c:
            c.execute(
                text(
                    "INSERT INTO chem_rules VALUES (:id,:scope,:version,:effective,:payload)"
                ),
                dict(
                    id=payload["id"],
                    scope=rule.key(),
                    version=rule.version,
                    effective=rule.effective_from,
                    payload=json.dumps(payload),
                ),
            )
            audit(c, actor, "rule.publish", payload["id"])
    except IntegrityError:
        raise HTTPException(409, "同范围的版本或生效日期已存在")
    return payload


def judge(record, value):
    for kind, result in [
        ("abnormal", "abnormal"),
        ("warning", "warning"),
        ("standard", "off_standard"),
    ]:
        threshold = record[kind + "_limit"]
        op = record["operator"]
        if op == "outside":
            hit = value < record["lower_" + kind] or value > threshold
        else:
            hit = {
                "gt": value > threshold,
                "ge": value >= threshold,
                "lt": value < threshold,
                "le": value <= threshold,
            }[op]
        if hit:
            return result
    return "normal"


@app.post("/api/samples", status_code=201)
def submit(sample: Sample, actor=Depends(identity)):
    allowed(actor, "analyst")
    try:
        with storage.engine.begin() as c:
            data = c.execute(
                text(
                    "SELECT payload FROM chem_rules WHERE scope=:scope AND effective_from<=:day ORDER BY effective_from DESC LIMIT 1"
                ),
                {
                    "scope": sample.key(),
                    "day": sample.sampled_at.astimezone(timezone.utc).date(),
                },
            ).scalar()
            if not data:
                raise HTTPException(422, "缺少该单位、工况与取样日期适用的标准")
            rule = json.loads(data)
            value = (
                sample.value
                if sample.basis == "reading"
                else abs(sample.value - sample.instrument_value)
            )
            judgment = judge(rule, value)
            payload = dict(
                **sample.model_dump(mode="json"),
                rule=rule,
                evaluated_value=value,
                judgment=judgment,
                actor=actor,
            )
            c.execute(
                text(
                    "INSERT INTO chem_samples VALUES (:sample_no,:rule_id,:actor,:payload)"
                ),
                dict(
                    sample_no=sample.sample_no,
                    rule_id=rule["id"],
                    actor=actor,
                    payload=json.dumps(payload),
                ),
            )
            if judgment == "abnormal":
                opened = utc()
                due = opened + timedelta(hours=hours[rule["level"]])
                opening = dict(
                    action="open",
                    actor=actor,
                    at=opened.isoformat(),
                    level=rule["level"],
                    note="按取样日期适用标准立案",
                )
                c.execute(
                    text(
                        "INSERT INTO chem_cases VALUES (:no,:level,'open',1,:due,:history)"
                    ),
                    dict(
                        no=sample.sample_no,
                        level=rule["level"],
                        due=due.isoformat(),
                        history=json.dumps([opening]),
                    ),
                )
                audit(c, actor, "case.open", sample.sample_no)
            audit(c, actor, "sample.submit", sample.sample_no)
    except IntegrityError:
        raise HTTPException(409, "样品编号已使用")
    return payload


@app.get("/api/rules")
def rules_list(actor=Depends(identity)):
    with storage.engine.connect() as c:
        return [
            json.loads(v)
            for v in c.execute(
                text(
                    "SELECT payload FROM chem_rules ORDER BY effective_from DESC,version DESC"
                )
            ).scalars()
        ]


@app.get("/api/samples")
def samples_list(actor=Depends(identity)):
    with storage.engine.connect() as c:
        return [
            json.loads(v)
            for v in c.execute(
                text("SELECT payload FROM chem_samples ORDER BY sample_no")
            ).scalars()
        ]


@app.get("/api/cases")
def cases(actor=Depends(identity)):
    with storage.engine.connect() as c:
        return [
            dict(
                dict(row),
                history=json.loads(row.history),
                overdue=row.status != "archived"
                and datetime.fromisoformat(row.due_at) < utc(),
            )
            for row in c.execute(
                text("SELECT * FROM chem_cases ORDER BY due_at")
            ).mappings()
        ]


class Action(Input):
    action: Literal["report", "review", "approve", "archive", "escalate"]
    revision: Annotated[int, Field(strict=True, ge=1)]
    note: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=2000)
    ]


steps = {
    "report": ("analyst", "open", "reported"),
    "review": ("reviewer", "reported", "reviewed"),
    "approve": ("supervisor", "reviewed", "approved"),
    "archive": ("supervisor", "approved", "archived"),
}


@app.post("/api/cases/{sample_no}/actions")
def transition(sample_no: str, command: Action, actor=Depends(identity)):
    action = command.action
    allowed(
        actor,
        *(("reviewer", "supervisor") if action == "escalate" else (steps[action][0],)),
    )
    with storage.engine.begin() as c:
        row = (
            c.execute(
                text("SELECT * FROM chem_cases WHERE sample_no=:no"), dict(no=sample_no)
            )
            .mappings()
            .first()
        )
        if not row:
            raise HTTPException(404, "异常单不存在")
        if row.revision != command.revision:
            raise HTTPException(409, "异常单版本不匹配")
        status, level, due = row.status, row.level, datetime.fromisoformat(row.due_at)
        if action == "escalate":
            if status in ("approved", "archived") or level == 3:
                raise HTTPException(409, "当前状态或等级不可升级")
            level += 1
            due = min(due, utc() + timedelta(hours=hours[level]))
        else:
            if status != steps[action][1]:
                raise HTTPException(409, "状态不支持该操作")
            status = steps[action][2]
        history = json.loads(row.history)
        history.append(
            dict(
                actor=actor,
                action=action,
                note=command.note,
                at=utc().isoformat(),
                level=level,
            )
        )
        changed = c.execute(
            text(
                "UPDATE chem_cases SET status=:status,level=:level,due_at=:due,history=:history,revision=revision+1 WHERE sample_no=:no AND revision=:revision"
            ),
            dict(
                no=sample_no,
                status=status,
                level=level,
                due=due.isoformat(),
                history=json.dumps(history),
                revision=row.revision,
            ),
        )
        if changed.rowcount != 1:
            raise HTTPException(409, "异常单已更新，请刷新")
        audit(c, actor, "case." + action, sample_no)
    return dict(sample_no=sample_no, status=status, revision=command.revision + 1)
