# PP-135 · 煤场出场账面依据到机组能效试算的可核验消耗血缘

基于 `lanxinova/coal-unit-efficiency` 默认分支 `fd868bed634bbfa026acd07614e9f3847532c7ce`，执行者 `session-20261201-batch4`。[能效 PR #9](https://github.com/lanxinova/coal-unit-efficiency/pull/9) 已合并至 `master`，固定合并提交 `3a37464610bb5ada15c6755738edfabea5a3051e`。

- 新增 `YardConsumptionEvidence` 模型与 `yard_consumption_lineage.py`：对煤场导出的 `yard-accounting/v1` 出场单 FIFO 依据重算规范化 JSON 的 `SHA-256` 摘要并校验千分吨守恒、时区偏移与单据状态，拦截篡改及伪造历史来源认证标志，支持 `request_id` 幂等重放与同单异摘要冲突 `409` 拦截。
- 新增 `POST /api/integration/coal-quality-preview/from-stockout`：将出场单全部 FIFO 批次逐一关联已保存的入厂化验测量依据，按实际扣减吨数自动折算加权入炉情景热值（`kJ/kg`）并调用反平衡引擎试算，显式保留 `is_direct_furnace_metering: false`（上仓账面情景而非给煤机直测）。同步新增 `GET /api/integration/unit-combustion-window/{unit_code}` 输出各负荷分区建议氧量区间与稳燃干燥无灰基挥发分（`Vdaf`）下限。
- 验证：本地 `ruff` 与 188 项测试通过；候选 PR 与 `master` 默认分支的 `backend`、`frontend`、`scenario_postgresql`（真实 PostgreSQL 16）三项 CI 全部通过。
