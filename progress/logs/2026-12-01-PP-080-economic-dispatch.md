# 2026-12-01 PP-080 电价、负荷、检修与燃料成本协同情景决策

- 仓库：`lanxinova/coal-unit-efficiency`
- 合并 PR：[PR #10](https://github.com/lanxinova/coal-unit-efficiency/pull/10)
- 默认分支提交：`532bec1a109e66ae4d677ba5678bbef5b04c64b3`
- 任务编号：`PP-080`

## 交付内容

1. **多约束可解释经营协同计算引擎**：
   - 新增 `backend/app/services/economic_dispatch.py` 与路由 `POST /api/dispatch/scenarios/compare`（`backend/app/routers/dispatch.py`），在同一份分时电价曲线（支持峰谷与负电价时段）、标煤单价、机组出力上下限、滑坡速率（`max_ramp_mw_per_h`）、启停成本、检修停机窗口（`maintenance_windows`）和低负荷热耗率惩罚曲线下，对比至少 2 个调度/燃料/检修协同情景。
2. **显式硬约束与财务明细可解释输出**：
   - 逐时段输出检修停机强制零出力校验、出力上下限约束、相邻时段爬坡率约束、负电价压低出力或停机收益变化，以及分项发电收入、燃料成本、厂用电扣减、启停成本与净边际贡献（`net_margin_yuan`）。
   - 不可行情景清晰列明违约时段与约束明细，禁止不可行方案进入最优推荐；并标注 `non_agc_advisory_notice` 声明仅作离线辅助分析。

## 验证证据

- 本地验证：`tests/test_economic_dispatch.py` 全部通过（涵盖鉴权与 RBAC、低负荷爬坡与检修窗口违约拦截、峰谷/负电价情景下的燃料与启停权衡对比、非有限输入与超界参数拒绝）；全量后端回归与语法检查通过。
- 远端 PR #10 及 `master` 默认分支三项 CI（`backend`、`frontend`、`scenario_postgresql`）全部通过。

## 明确边界

- 本模块为确定性、可解释的离线多情景模拟评估接口，不连接电网现货交易平台或 AGC 自动发电控制系统，也不代表电厂实际结算利润。
