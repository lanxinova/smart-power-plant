# 2026-12-01 PP-070 设备故障预测口径与概率校准评估

- 仓库：`lanxinova/equipment-inspection`
- 合并 PR：[PR #21](https://github.com/lanxinova/equipment-inspection/pull/21)
- 默认分支提交：`9a1755a85a74b1fb88b6814e18facbb42c97b7fa`
- 任务编号：`PP-070`

## 交付内容

1. **显式故障预测口径与未校准边界**：
   - 在 `backend/app/services/risk_calibration.py` 与 `backend/app/api/predictive.py` 中，将原有 `GET /api/predictive/ranking` 的 90 天规则打分与 sigmoid 映射显式标注 `is_calibrated_probability: false`、`probability_kind: "uncalibrated_heuristic_score"`、`target_failure_mode`、`horizon_days` 与适用边界，杜绝把启发式得分误当成经校准故障概率。
2. **时间顺序零泄漏回测与基线对比**：
   - 新增 `POST /api/predictive/backtest`，基于数据库持久化历史缺陷与工单记录按时间切分（截断日前仅使用过去 90 天特征、截断日后 `(t, t + horizon_days]` 窗口内是否发生指定故障类型 `CRITICAL_DEFECT` / `EMERGENCY_WO` / `CRITICAL_OR_EMERGENCY` 定义标签），避免未来数据泄漏。
   - 输出并对比两个显式基线：先验发生率基线（`prevalence_baseline`）与未校准启发式 Sigmoid 基线（`uncalibrated_heuristic_baseline`）。
3. **Platt 逻辑回归概率校准与退化保护**：
   - 新增 `POST /api/predictive/calibrate`，在训练段拟合一维 Platt 逻辑回归并在时间留出测试段输出 `Brier Score`、`Brier Skill Score (BSS)`、`ECE`（期望校准误差）、`ROC-AUC` 与分箱可靠性表（`reliability_bins`）。
   - 当样本量不足、测试集正负类不全或校准后相对未校准基线无增益时自动触发退化保护（`DEGRADED_INSUFFICIENT_SAMPLES` / `DEGRADED_SINGLE_CLASS` / `DEGRADED_NO_SKILL_GAIN`），回退为未校准风险排序并明确给出原因。
4. **前端安全依赖更新**：
   - 将 `frontend/package.json` 中的 `react-router-dom` 升级至 `7.18.7`，消除前端依赖审计告警。

## 验证证据

- 本地验证：`test_predictive_calibration.py` 全部通过（含显式口径元数据、时间顺序防泄漏、合成良性数据校准后 Brier/ECE 改善及小样本/单类别退化保护）；前端 `npm audit --audit-level=low` 0 漏洞、`npm run build` 与 `npm test`（20/20）全部通过。
- 远端 PR #21 五项 CI 全部通过（`backend`、`frontend`、`postgresql`、`safety_contract`、`compose-browser`）；`main` 默认分支 `backend`、`frontend`、`postgresql`、`safety_contract` 四项检查全部成功。

## 明确边界

- 全部回测与校准均基于合成故障与工单样本验证，未接入真实电厂振动/油液/温度监测信号，也不构成现场检修周期调整或工业级故障概率认证依据。
