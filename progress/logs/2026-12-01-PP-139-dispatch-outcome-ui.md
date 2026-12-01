# 2026-12-01 PP-139 经营协同情景比选与燃烧建议效果归因前端工作台

- 仓库：`lanxinova/coal-unit-efficiency`
- 合并 PR：[PR #12](https://github.com/lanxinova/coal-unit-efficiency/pull/12)
- 默认分支提交：`f6f4e7dfe65a8cf235cb0cdc9a75157d8854c87d`
- 任务编号：`PP-139`

## 交付内容

1. **电价、负荷、检修与燃料成本协同比选工作台（`/dispatch`）**：
   - 新增 `frontend/src/pages/DispatchCompare.tsx` 并接入路由与侧边栏（`App.tsx`、`Layout.tsx`），对接 `POST /api/dispatch/scenarios/compare`。
   - 支持分时电价（负电价红柱高亮）、检修停运窗口、最小稳燃出力、最大爬坡速率、标煤单价、启停成本与部分负荷热耗率惩罚系数编辑；内置“负电价+检修情景”与“违约拦截情景”一键预设，并列呈现方案 A/B 硬约束违约拦截明细、净边际贡献拆分及 ECharts 电价-出力双轴曲线。
2. **燃烧优化建议执行效果归因与失败复盘面板（`/optimization`）**：
   - 升级 `frontend/src/pages/Optimization.tsx` 与 `frontend/src/api/types.ts`，顶部接入 `GET /api/optimization/feedback-summary`，严格分列可比预测汇总与归因实测汇总，展示干扰剔除统计、失败复盘清单（`retrospective_failures`）与策略灵敏度重校准提示。
   - 在已采纳（`ADOPTED`）建议行新增“效果归因 / 复盘”入口，支持查看既有归因证据（`GET /api/optimization/{id}/outcome`）或选择同一机组时间递增的前后对照快照发起 UUID 幂等归因验证（`POST /api/optimization/{id}/verify-outcome`）。

## 验证证据

- 本地验证：`npm run build`（`tsc -b && vite build`）通过，全部既有页面与类型零回归。
- 远端 PR #12 与 `master` 默认分支三项 CI（`backend`、`frontend`、`scenario_postgresql`）全部通过。

## 明确边界

- 经营协同比选与建议归因工作台均属离线只读/台账级辅助分析界面，不向 AGC/DCS 下发控制指令，不替代现货结算账单，也不自动修改线上优化器参数。
