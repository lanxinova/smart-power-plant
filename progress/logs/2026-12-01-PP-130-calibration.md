# PP-130 · 设备周期维护与计量检定提醒去重

基于 `lanxinova/equipment-inspection` 默认分支 `903f75ffd3ee535a8b350457ff10b819cca6510e`，执行者 `session-20261201-batch2`。[设备 PR #20](https://github.com/lanxinova/equipment-inspection/pull/20) 已合并至 `main`，固定合并提交 `cacc7515e00bf64b2572bee44aa2ce7fb5421866`。

- 新增 `0007_calibration_reminders` Alembic 迁移及 SQLite/PostgreSQL 双库结构契约检查，在 `equipments` 新增可空 `calibration_plan`、`calibration_state`，既有路线与历史任务保持不变。
- 新增 `backend/app/services/calibration.py`、设备台账四条 API 及 `sweep_calibration_reminders` 定时任务：支持 `CALIBRATION`（检定）与 `MAINTENANCE`（周期维护）计划配置、只读临期/超期状态查询、行锁保护下的同周期单调阶段（`OK → DUE_SOON → OVERDUE`）幂等去重扫描，以及复检续期推进新周期与篡改 `409` 拦截。
- 验证：本地迁移、提醒去重及 `interview_demo.py`（35 项断言）通过；候选 PR 的 `backend`、`frontend`、`safety_contract`、`compose-browser`、`postgresql` 五项工作流及 `main` 默认分支检查全部成功。
