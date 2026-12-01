# 2026-12-01 PP-090 燃烧建议执行效果归因与策略反馈闭环

- 仓库：`lanxinova/coal-unit-efficiency`
- 合并 PR：[PR #11](https://github.com/lanxinova/coal-unit-efficiency/pull/11)
- 默认分支提交：`e6e4f5fdcbc836a71fd7c44582a4bd06241c4c61`
- 任务编号：`PP-090`

## 交付内容

1. **建议执行效果归因数据模型与接口**：
   - 新增 `backend/app/models/optimization_outcome.py`（`optimization_outcomes` 持久化表）与 `backend/app/services/outcome_feedback.py`，并在 `backend/app/routers/optimization.py` 暴露：
     - `POST /api/optimization/{sugg_id}/verify-outcome`：要求建议已处于 `ADOPTED` 状态，基于 `UUID` `request_id` 实现幂等重放（`200`）与重复归因保护（`409`），强校验执行前后快照属于同一机组且时间单调递增。
     - `GET /api/optimization/{sugg_id}/outcome`：查看单条建议的归因证据与复盘备注。
     - `GET /api/optimization/feedback-summary`：按机组汇总可比样本、干扰剔除样本、预测与实测煤耗降幅/收益对比、失败复盘清单（`retrospective_failures`）及策略灵敏度重校准提示（`RECALIBRATE_SENSITIVITY_OVERESTIMATING` / `POLICY_TRACKING_ACCEPTABLE` / `INSUFFICIENT_COMPARABLE_OUTCOMES`）。
2. **负荷与煤质干扰控制及预测/实测严格分列**：
   - 自动检测执行前后快照的负荷漂移率（默认容差 `<= 5%`）与入炉煤低位热值漂移率（默认容差 `<= 3%`）；任一超限时标记 `CONFOUNDED_LOAD_SHIFT` / `CONFOUNDED_COAL_LHV_SHIFT` / `CONFOUNDED_LOAD_AND_COAL` 与判定 `CONFOUNDED_INCONCLUSIVE`，并将归因实测收益严格置 `0`，避免把电网调负荷或换煤带来的煤耗变化误算为优化建议收益。
   - 在返回体和汇总中将 `predicted`（建议阶段预测值）与 `measured`（正平衡执行前后实测值及归因收益）严格分列；实测煤耗不降反升（`measured_coal_rate_drop < 0`）时标记为 `DEGRADED_REVIEW_REQUIRED` 并强制纳入失败复盘列表与灵敏度修正信号。

## 验证证据

- 本地验证：`tests/test_optimization_feedback.py` 与全量后端 `191 passed` 全部通过（涵盖 401/403 权限校验、未采纳 409、时间倒置 422、UUID 幂等重放与冲突拦截、负荷/煤质双漂移归因置零、负收益劣化入复盘及灵敏度高估重校准触发）。
- 远端 PR #11 及 `master` 默认分支三项 CI（`backend`、`frontend`、`scenario_postgresql`）全部通过。

## 明确边界

- 所有快照与归因验证均在模拟工况与离线台账中完成，不接入真实 DCS 实时测点，也不自动改写线上优化器参数（策略重校准信号需由人工工程师复核确认）。
