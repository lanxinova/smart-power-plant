# PP-133 · 燃料作业风险措施核查与未落实项幂等转隐患

基于 `lanxinova/plant-safety` 默认分支 `18e5892a8a70a119281bf4d0ff0f74bfdaaeb909`，执行者 `session-20261201-batch3`。[安全 PR #8](https://github.com/lanxinova/plant-safety/pull/8) 已合并至 `main`，固定合并提交 `08a34543f87a86651e898c315749df59c6ee3e8e`。

- 新增 `/api/fuel-safety` 风险目录与作业核查接口：将卸煤抑尘防自燃、原煤仓清堵受限空间、输煤皮带停电挂牌急停、采制样机械联锁四类风险及管控措施挂入检查项（含虚构规程条款只读引用），强制校验适用性与现场核查证据，不适用项须填写原因且不计入不符合项。
- 新增 `POST /api/fuel-safety/records/{record_id}/measures/{seq}/confirm-hazard`：复用既有隐患单号分配、整改期限策略与凭据指纹，并发或重复提交同一未落实措施仅生成一条隐患单（幂等重放返回既有隐患，篡改等级参数返回 `409`）；经整改提交与安全员复核销号后，可从燃料措施直接通过 `hazard_trace` 反查完整整改记录与复核意见。
- 验证：本地 `ruff` 与 99 项 SQLite 测试通过；候选 PR 与 `main` 默认分支的 `backend`、`postgresql`（真实 PostgreSQL 16 含并发幂等确认回归）、`frontend` 三项 CI 全部通过。仅使用虚构规程与模拟栈桥作业，不替代现场两票与法定安全台账。
