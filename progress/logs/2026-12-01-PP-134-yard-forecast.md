# PP-134 · 煤场滚动库存预测、断档预警与防二次扣账作业记录

基于 `lanxinova/coal-yard-management` 默认分支 `d441abbd3723c329c0d15741f70ccfb00ec7f0d4`，执行者 `session-20261201-batch3`。[煤场 PR #10](https://github.com/lanxinova/coal-yard-management/pull/10) 已合并至 `master`，固定合并提交 `0f1f07cf80fa7a318f7e801327376eb568e4b6e1`。

- 新增 `POST /api/forecast/simulate` 与 `backend/app/services/forecast.py`：基于当前账面期初批次库存（同煤种多批次按千分吨 `Decimal` 精确汇总）与调用方输入的模拟到货、模拟日耗生成滚动预测曲线，显式返回模拟假设（`assumptions`）与缺数项（`missing_data`，如缺失煤质指标或未填日耗日期），完整支持零消耗（静态可用天数为 `null` 不除零）与中途断档缺口吨数预警。
- 新增 `YardOperationLog` 模型与 `/api/operations` 接口：归垛、取煤上仓、翻堆散热、压实等现场作业记录强制只读引用既有入场单或已核准出场单（拒绝未审批出场单与超单据吨数登记），支持 `request_id` 幂等重放，严禁二次扣减或增加账面库存，同时完整保留 `PP-060` 四维配煤与标煤单价比较能力。
- 验证：本地 `ruff` 与 67 项测试通过；候选 PR 与 `master` 默认分支的 `backend`、`frontend`、`evidence_postgresql`（真实 PostgreSQL 16 含预测与防二次扣账回归）三项 CI 全部通过。仅作只读辅助推演与模拟台账，不接入 DCS 实时给煤量或财务结算。
