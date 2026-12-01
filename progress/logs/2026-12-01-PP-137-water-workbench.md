# PP-137 · 制水管理持久化台账、角色权限、异常闭环与趋势看板

基于 `lanxinova/smart-power-plant` 默认分支 `5ecfa353ef3895f903f1f91793271659699ecac8`，执行者 `session-20261201-batch4`。[主仓 PR #24](https://github.com/lanxinova/smart-power-plant/pull/24) 已合并至 `main`，固定合并提交 `f04ddd9870b901f5fc2ccee9dd4be677766774ae`。

- 完整保留 `projects/water-treatment-management/analysis.py` 与 `test_analysis.py` 标准库离线 CLI 向后兼容（累计回收率 `75%`、单位产水成本 `0.50 元/m³`、首班同工况相对渗透率 `80%` 完全一致）。
- 新增双库编号 SQL 迁移（`001.sql`，SQLite / PostgreSQL 串行化启动）与 FastAPI 台账后端：实现 `viewer` / `operator` / `reviewer` / `supervisor` 四角色权限隔离、`/api/audit` 写入留痕、制水线拓扑与同工况基线管理、行锁防重叠班次录入、`0.001 m³` 水量闭合校验，以及相对渗透率/回收率越限同事务建异常单与乐观锁 `revision` 复核销号闭环。
- 新增 React + TypeScript 回收率/膜渗透率趋势看板、`compose.yaml` 与 `.github/workflows/water_treatment.yml` 容器化 PostgreSQL 16 端到端验收。候选 PR 的 `water_treatment` 与 `progress` 检查、默认分支合并提交的 `water_treatment` 检查均通过；仅使用虚构制水线数据，无现场 PLC/DCS 协议适配器。
