# 2026-12-01 PP-138 设备故障预测校准与可靠性曲线前端工作台

- 仓库：`lanxinova/equipment-inspection`
- 合并 PR：[PR #22](https://github.com/lanxinova/equipment-inspection/pull/22)
- 默认分支提交：`847be67104478cf79e58f12a0dfa98071346f9b5`
- 任务编号：`PP-138`

## 交付内容

1. **未校准启发式口径显式披露**：
   - 更新 `frontend/src/pages/PredictiveMaintenance.tsx` 与 `frontend/src/types/index.ts`，顶部增加口径横幅显式声明 Top 30 风险排行来自 `HEURISTIC_UNCALIBRATED`（90 天规则打分 + 未校准 Sigmoid），替换原“平均失效概率”统计卡为“启发式风险均值（未校准）”，并在排行表格逐行标记未校准标签。
2. **时间留出回测与 Platt 概率校准前端工作台**：
   - 在 `frontend/src/api/index.ts` 与 `frontend/src/utils/predictiveCalibration.ts` 中接入 `POST /api/predictive/backtest` 与 `POST /api/predictive/calibrate`，支持按目标故障类型、预测窗口、回看天数与截断步长自动构造无未来信息泄漏的严格递增 UTC 截断时点，同时内置良性验证集（触发 `CALIBRATED_VALIDATED`）、小样本退化保护（触发 `DEGRADED_INSUFFICIENT_LABELS`）与非单调拒收（触发 `CALIBRATION_REJECTED_USE_BASELINE`）三类合成演练预设。
   - 新增先验发生率基线、未校准启发式 Sigmoid 与 Platt 校准模型的 `Brier` / `ECE` / `ROC-AUC` / `Top-K 精度` / `BSS` 对比表及 ECharts 分箱可靠性曲线（对照理想校准线 `y=x`）。
3. **前端单测与真实 Chromium 容器端到端验收**：
   - 新增 `frontend/tests/predictive-calibration.test.mjs` 与 Playwright 端到端测试 `frontend/e2e/predictive-calibration.spec.ts`，在真实 Docker Compose（PostgreSQL + 后端 + 前端）与 Chromium 浏览器中验证口径披露、Platt 校准增益、可靠性图展示以及小样本/非单调退化保护。

## 验证证据

- 本地验证：`npm test` 24/24 通过、`npm run build`（`tsc && vite build`）通过、`npm audit --audit-level=low` 0 漏洞，三类合成预设已直接通过后端真实 `run_calibration_evaluation` 引擎核验。
- 远端 PR #22 五项 CI（`backend`、`frontend`、`postgresql`、`safety_contract`、`compose-browser` 真实浏览器验收）与 `main` 四项默认分支检查全部通过。

## 明确边界

- 所有回测与校准演练均基于模拟和合成样本验证，未接入现场振动/温度传感器数据，也不替代检修规程与工业可靠性认证。
