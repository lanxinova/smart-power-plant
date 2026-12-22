"""Fixed endpoints. A browser cannot select a host, an upstream route or credentials."""
from dataclasses import dataclass
import math


@dataclass(frozen=True)
class Module:
    title: str
    group: str
    fields: dict[str, str]
    path: str = "/api/dashboard/overview"
    auth: str = "form"


MODULES = {
    "procurement": Module("燃料采购", "燃料供应", {
        "active_suppliers": "在用供应商", "active_contracts": "执行合同",
        "in_transit_orders": "在途订单", "month_delivered_tons": "本月到货 · t"}),
    "transport": Module("煤炭运输", "燃料供应", {
        "total_vehicles": "车辆总数", "today_transports": "今日运输",
        "pending_alerts": "待处理告警", "severe_alerts": "严重告警"}),
    "quality": Module("煤质化验", "燃料供应", {
        "total_batches": "化验批次", "today_batches": "今日批次",
        "pending_alerts": "待处理告警", "severe_alerts": "严重告警"}),
    "yard": Module("煤场管理", "燃料供应", {
        "total_inventory": "库存 · t", "today_in_tons": "今日入场 · t",
        "today_out_tons": "今日出场 · t", "pending_stocktakes": "待审盘点"}),
    "efficiency": Module("燃煤能效", "发电运行", {
        "fleet.unit_count": "机组数", "fleet.total_load_mw": "总负荷 · MW",
        "fleet.avg_net_coal_rate": "平均供电煤耗 · g/kWh", "fleet.open_alerts": "未关闭告警"}),
    "metering": Module("燃气计量", "发电运行", {
        "running_stations": "运行站点", "online_gc": "在线色谱仪",
        "last_24h_volume_nm3": "24 小时气量 · Nm³", "latest_hhv_mj_nm3": "高位热值 · MJ/Nm³"}),
    "turbine": Module("燃机性能", "发电运行", {
        "gas_turbines.running": "运行燃机", "combined_cycle_units": "联合循环机组",
        "generation_24h_mwh": "24 小时发电 · MWh", "alerts.open": "未关闭告警"},
        "/api/v1/dashboard/summary", "json"),
    "equipment": Module("设备点检", "设备安全", {
        "equipment.total": "设备总数", "equipment.running": "运行设备",
        "today_tasks.completed": "今日完成", "defects.open": "未闭环缺陷"}),
    "safety": Module("安全管理", "设备安全", {
        "total_hazards": "隐患总数", "pending_count": "待处理",
        "overdue_count": "逾期", "major_count": "重大隐患"}),
    "emission": Module("环保监测", "水化与环保", {
        "cems.online": "在线监测设备", "cems.fault": "故障设备",
        "alerts.open": "未关闭告警", "compliance_30d_pct": "30 日合规率 · %"}),
    "chemistry": Module("化学监督", "水化与环保", {"count": "化验样本"}, "/api/samples", "basic"),
    "water": Module("制水管理", "水化与环保", {"count": "制水班次"}, "/api/shifts", "basic"),
}


def payload(response):
    response.raise_for_status()
    body = response.json()
    return body.get("data", body) if isinstance(body, dict) else body


async def login(client, module, service):
    import httpx
    creds = {"username": service["username"], "password": service["password"]}
    if module.auth == "basic":
        return httpx.BasicAuth(creds["username"], creds["password"])
    endpoint = "/api/v1/auth/login" if module.auth == "json" else "/api/auth/login"
    options = {"json" if module.auth == "json" else "data": creds}
    token = payload(await client.post(endpoint, **options))["access_token"]
    if not isinstance(token, str) or not token or not token.isascii() or not token.isprintable():
        raise ValueError("invalid service response")
    client.headers["Authorization"] = "Bearer " + token
    return None


def project(module, body):
    if module.auth == "basic":
        if not isinstance(body, list):
            raise ValueError("expected list")
        body = {"count": len(body)}
    metrics = []
    for key, label in module.fields.items():
        value = body
        for segment in key.split("."):
            value = value[segment]
        if value is not None and (type(value) not in (float, int) or not math.isfinite(value)):
            raise ValueError("expected finite metric")
        metrics.append({"key": key, "label": label, "value": value})
    return metrics


async def snapshot(key, service, transport=None):
    import httpx
    module = MODULES[key]
    async with httpx.AsyncClient(base_url=service["url"], transport=transport,
                                 trust_env=False, timeout=5, follow_redirects=False) as client:
        auth = await login(client, module, service)
        return project(module, payload(await client.get(module.path, auth=auth)))
