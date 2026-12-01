# 2026-12-01 PP-142 燃机性能血缘验签与 ISO 2314 / 联合循环试算前端工作台

- 仓库：`lanxinova/gas-turbine-performance`
- 合并 PR：[PR #4](https://github.com/lanxinova/gas-turbine-performance/pull/4)
- 默认分支提交：`0057494a682a559e015c4601bfd1d9b28eb9e6b9`
- 任务编号：`PP-142`

## 交付内容

1. **燃气计量血缘验签与试算页面（`/lineage-preview`）**：
   - 新增 `frontend/src/pages/GasLineagePreview.tsx` 并接入 `App.tsx` 与 `AppLayout.tsx` 侧边栏（“血缘试算”），对接 `POST /api/v1/integration/fuel-lineage/preview`。
   - 支持粘贴来自 `gas-fuel-metering` 导出的 `gas-metering-lineage/v1` JSON，内置“载入合法带签血缘”与“载入摘要篡改演练”一键预设，直观呈现 `SHA-256` 验签通过标记、422 篡改拦截报错、ISO 2314 修正出力/效率/热耗率、联合循环总出力/热效率、沃泊指数偏差与上游检定状态提醒。
2. **验证与边界**：
   - 本地 `tsc -b && vite build` 通过；远端 PR #4 与 `main` 默认分支 `backend`、`frontend` 检查全部通过。
   - 试算结果零落库，不接入现场 DCS 或贸易结算系统。
