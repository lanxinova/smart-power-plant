# 化学监督模块接续

先读 [主仓 AGENTS.md](../../AGENTS.md)、[AI 导入指南](../../AI-IMPORT.md) 和 [本模块 README](README.md)。现有交付参见 [化学专项验收](../../progress/logs/2026-11-30-PP-122-chemistry.md)。

- API、权限和异常流转在 `backend/main.py`，数据库启动迁移在 `backend/storage.py` 与 `backend/migrations/`，工作台在 `frontend/src/main.tsx`。
- 规则按采样 UTC 日期选择生效版本；样品保存规则快照。只有正式异常生成处置单。变更时复核标准、预警、正式异常、权限与过时 revision。
- 先运行后端 `python -m pytest -q`，前端变更执行 `npm ci && npm run build`。迁移或状态更新变更按 README 增加隔离 PostgreSQL 验证。演示仅用虚构规则和样品。
