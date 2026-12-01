# 制水管理工作台与离线分析 · AI 交接

项目随 `lanxinova/smart-power-plant` 主仓导入。先读 [模块 AGENTS.md](AGENTS.md)、[公式与演示](README.md) 和 [PP-126 验收记录](../../progress/logs/2026-11-30-PP-126-water.md)。

## 业务链路

1. **离线 CLI 链路**：虚构拓扑与班次 JSON → `analysis.py` 校验拓扑、无重叠班次与 `0.001 m³` 水量闭合 → 输出累计回收率、单位产水成本与同工况相对渗透率。
2. **持久化工作台链路（PP-137）**：主管配置制水线/基线/费率（`POST /api/lines`） → 运行员登记闭合班次（`POST /api/shifts`，SQLite/PostgreSQL 行锁防时间重叠） → 膜渗透率或回收率越限自动建异常单 → 运行员提交处置（`POST /api/anomalies/{id}/action`）与复核员销号/退回（`POST /api/anomalies/{id}/review`） → 前端趋势看板与审计留痕（`/api/audit`）。

## 源码入口

- 离线 CLI 与单测：`analysis.py`、`demo.json`、`test_analysis.py`
- 后端服务与编号迁移：`backend/main.py`、`backend/storage.py`、`backend/migrations/001.sql`、`backend/test_water.py`
- 前端看板与容器编排：`frontend/src/main.tsx`、`compose.yaml`

## 局部回归

- 在本目录运行：`python -m unittest -v` 与 `python analysis.py demo.json`
- 在 `backend/` 运行：`python -m pytest -q`
- 在 `frontend/` 运行：`npm ci && npm run build`
