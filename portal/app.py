"""One process owns the demonstration's expiring sessions and request budget."""
import asyncio
from collections import defaultdict, deque
from datetime import datetime, timezone
import json
import logging
import os
from pathlib import Path
from secrets import token_urlsafe
import time
from urllib.parse import urlsplit

import httpx
from fastapi import FastAPI, Depends, HTTPException, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from starlette.concurrency import run_in_threadpool

from .accounts import verify
from . import telemetry, flows, alarms, queries, cost
from .catalog import MODULES, snapshot

STATIC = Path(__file__).parent / "static"
log = logging.getLogger("uvicorn.error")
TTL = 8 * 3600


class Credentials(BaseModel):
    username: str = Field(min_length=1, max_length=48)
    password: str = Field(min_length=1, max_length=128)


def load():
    return create(json.loads(Path(os.getenv("PLANT_CONFIG", "portal.local.json")).read_text("utf8")))


def create(config, transport=None, clock=time.monotonic):
    users = config["users"]
    services = config["services"]
    if not users or any(set(u["modules"]) - MODULES.keys() for u in users.values()):
        raise ValueError("invalid accounts")
    for key, service in services.items():
        address = urlsplit(service["url"])
        if (key not in MODULES or address.scheme not in ("http", "https") or not address.hostname
                or address.username or address.query or address.fragment or address.path.strip("/")):
            raise ValueError("invalid service origin")
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
    app.mount("/static", StaticFiles(directory=STATIC))
    sessions = {}
    attempts = defaultdict(deque)
    secure = config.get("secure", True)
    cookie = "__Host-plant" if secure else "plant"
    budget = asyncio.Semaphore(4)

    @app.exception_handler(RequestValidationError)
    async def invalid(request, exc):
        return JSONResponse({"detail": "输入格式错误"}, 422)

    @app.middleware("http")
    async def protect(request, call_next):
        if request.method not in {"GET", "HEAD"}:
            origin = request.headers.get("origin")
            if (request.headers.get("x-plant") != "1"
                    or (origin and origin != str(request.base_url).rstrip("/"))):
                return JSONResponse({"detail": "请求来源不匹配"}, 403)
        response = await call_next(request)
        response.headers.update({
            "Cache-Control": "no-store",
            "Content-Security-Policy": "default-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'",
            "X-Content-Type-Options": "nosniff",
            "Referrer-Policy": "no-referrer",
        })
        return response

    async def current(request: Request):
        sid = request.cookies.get(cookie)
        session = sessions.get(sid)
        if not session or clock() >= session[1]:
            sessions.pop(sid, None)
            raise HTTPException(401, "请重新登录")
        return session[0]

    def profile(name):
        user = users[name]
        available = [kind for kind, scope in flows.SCOPE.items()
                     if config.get("demo_flows") and user["role"] == "operator"
                     and set(scope) <= set(user["modules"])]
        return {"name": name, "role": user["role"], "flows": available, "modules": [
            {"id": key, "title": mod.title, "group": mod.group, "configured": key in services}
            for key, mod in MODULES.items() if key in user["modules"]]}

    @app.get("/")
    async def index():
        return FileResponse(STATIC / "index.html")

    @app.post("/api/login")
    async def sign_in(body: Credentials, request: Request, response: Response):
        now = clock()
        ip = request.client.host
        for host in list(attempts):
            if not attempts[host] or now - attempts[host][-1] >= 60:
                del attempts[host]
        recent = attempts[ip]
        while recent and now - recent[0] >= 60:
            recent.popleft()
        if len(recent) >= 10:
            raise HTTPException(429, "尝试次数过多，请稍后再试")
        recent.append(now)
        async with budget:
            if not await run_in_threadpool(verify, users, body.username, body.password):
                raise HTTPException(401, "账号或密码有误")
        attempts.pop(ip, None)
        for old, (_, end) in list(sessions.items()):
            if end <= now or old == request.cookies.get(cookie):
                sessions.pop(old, None)
        if len(sessions) >= 1000:
            raise HTTPException(503, "会话已满")
        sid = token_urlsafe(32)
        sessions[sid] = (body.username, now + TTL)
        response.set_cookie(cookie, sid, secure=secure, httponly=True, samesite="strict", max_age=TTL)
        return profile(body.username)

    @app.post("/api/logout")
    async def sign_out(request: Request, response: Response):
        sessions.pop(request.cookies.get(cookie), None)
        response.delete_cookie(cookie, secure=secure, httponly=True, samesite="strict")
        return {"ok": True}

    @app.get("/api/me")
    async def me(name=Depends(current)):
        return profile(name)

    @app.get("/api/modules/{key}")
    async def module(key: str, name=Depends(current)):
        if key not in users[name]["modules"] or key not in MODULES:
            raise HTTPException(403, "无此专业权限")
        if key not in services:
            raise HTTPException(503, "尚未接入业务服务")
        try:
            metrics = await asyncio.wait_for(snapshot(key, services[key], transport), 10)
        except (httpx.HTTPError, ValueError, TypeError, KeyError, TimeoutError, OverflowError) as error:
            log.warning("module=%s failure=%s", key, type(error).__name__)
            raise HTTPException(502, "业务服务不可用或数据格式异常") from None
        log.info("actor=%s module=%s", name, key)
        return {"metrics": metrics, "source": MODULES[key].path,
                "received": datetime.now(timezone.utc).isoformat()}

    telemetry.attach(app, users, current)
    flows.attach(app, config, current, transport)
    alarms.attach(app, config, current)
    queries.attach(app, users, current)
    cost.attach(app, users, current)
    return app
