# 化学监督工作台 · AI 交接

项目随 `lanxinova/smart-power-plant` 主仓导入。先读 [模块 AGENTS.md](AGENTS.md)、[运行与角色说明](README.md) 和 [PP-122 验收记录](../../progress/logs/2026-11-30-PP-122-chemistry.md)。首版合并提交为 `bcb758471256669b5d808b11250a06c67ba6c6db`。

## 从哪条链路读代码

主管发布规则 → 化验员登记样品或离线仪表比对 → 按采样日期选择规则并冻结引用 → 正式异常立案 → 上报、复核、批准、归档 → 审计。

| 改动 | 入口 |
|---|---|
| 规则、化验、异常与角色 | [backend/main.py](backend/main.py) |
| 数据持久化和升级 | [backend/storage.py](backend/storage.py)、[首版迁移](backend/migrations/001.sql) |
| 表单与异常处理界面 | [frontend/src/main.tsx](frontend/src/main.tsx)、[字段映射](frontend/src/model.ts) |
| 功能验证 | [backend/test_chemistry.py](backend/test_chemistry.py)、[Compose](compose.yaml) |

## 变更核查

规则按介质、测点、指标、单位、工况与评价依据匹配，按采样 UTC 日期选择版本。区分偏离质量标准、预警和正式异常。状态流转需要对应角色和匹配 revision，审计与业务写入位于同一事务。

后端按 README 安装依赖后，在 `backend/` 运行 `python -m pytest -q`。涉及迁移或竞争更新时增加隔离的 PostgreSQL 验证。修改界面在 `frontend/` 运行 `npm ci && npm run build`。本项目使用模拟数据和演示角色进行离线培训。
