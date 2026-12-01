# PP-136 · 配煤稳燃挥发分下限与机组氧量 / SCR 脱硝 NOx 耦合校核

基于 `lanxinova/coal-yard-management` 默认分支 `0f1f07cf80fa7a318f7e801327376eb568e4b6e1`，执行者 `session-20261201-batch4`。[煤场 PR #11](https://github.com/lanxinova/coal-yard-management/pull/11) 已合并至 `master`，固定合并提交 `343bb669739f7a6bf68df89de4102e475e6e6ac2`。

- 新增 `backend/app/services/blend_combustion.py` 并接入 `/api/blends/compare`、`/compare-lab`、`/compare-cost`：支持人工声明批次干燥无灰基挥发分（`Vdaf`）或从入厂化验（干燥基挥发分 `Vd`、灰分 `Ad`、收到基全水分 `Mt`）精确折算混煤 `Vdaf`。
- 支持跨仓读取 `coal-unit-efficiency` 的负荷分区（深度调峰 `<50%` 负荷 `Vdaf >= 22%`、中低负荷 `18%`、高负荷 `15%`）与建议运行氧量区间，并核验 `emission-monitoring` 的 `6%` 基准氧 `NOx` 超低排放标准（拒绝 `15%` 燃机基准氧），联合校核稳燃边界、过量空气及低挥发分耦合下的炉膛原始 `NOx` 与 SCR 出口 `NOx` 排放裕度；前端 `BlendCompare.tsx` 同步扩展耦合试算面板。
- 验证：本地 `ruff`、69 项 `pytest` 与前端构建通过；候选 PR 与 `master` 默认分支的 `backend`、`frontend`、`evidence_postgresql`（真实 PostgreSQL 16）三项 CI 全部通过。仅作离线辅助方案评估，不替代燃烧调整试验或 CEMS 实测。
