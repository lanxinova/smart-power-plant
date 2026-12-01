# 2026-12-01 PP-143 燃气计量标况热值血缘导出前端工作台

- 仓库：`lanxinova/gas-fuel-metering`
- 合并 PR：[PR #8](https://github.com/lanxinova/gas-fuel-metering/pull/8)
- 默认分支提交：`75cef1ce8f8127401161e12deba60daa4c1537a8`
- 任务编号：`PP-143`

## 交付内容

1. **标况热值血缘导出页面（`/lineage-export`）**：
   - 扩展 `frontend/src/api/resources.ts` 并新增 `frontend/src/pages/LineageExportPage.tsx`，接入 `App.tsx` 与 `AppLayout.tsx` 侧边栏（“血缘导出”），对接 `GET /api/integration/fuel-lineage/export`。
   - 支持加载 `VALID` 计量读数与 `VALID` 气相色谱读数、配置操作者时区、时间依据说明与最大时间差，展示双单位热值（`MJ/Nm³` 与 `kJ/Nm³`）、`20℃ / 101.325 kPa` 参比标况、计量站/色谱仪检定状态快照及规范 `SHA-256` 摘要，并提供一键复制规范 JSON 载荷衔接 `gas-turbine-performance` 血缘试算页。
2. **验证与边界**：
   - 本地 `tsc -b && vite build` 通过；远端 PR #8 与 `main` 默认分支 `backend`、`frontend` 检查全部通过。
   - 导出载荷仅作跨系统离线能效核验依据，不作为贸易交接结算或在线 DCS 闭环控制信号。
