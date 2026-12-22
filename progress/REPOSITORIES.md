# 仓库与代码基线

主仓集成层 [PP-153 至 PP-156 · #38](https://github.com/lanxinova/smart-power-plant/pull/38) · `e43181966ca6e2443f6f3ee06a7ca3b4f840f10e` · [证据](logs/2026-12-22-PP-153-portal.md)。

主仓集成层 [PP-151 至 PP-152 · #37](https://github.com/lanxinova/smart-power-plant/pull/37) · `361fcf37543e378e5a731271be0c425e525af5b7` · [证据](logs/2026-12-22-PP-151-portal.md)。

主仓集成层 [PP-148 至 PP-150 · #36](https://github.com/lanxinova/smart-power-plant/pull/36) · `c42b74a87e91198ed025d83486a746c597913d49` · [证据](logs/2026-12-22-PP-148-portal.md)。

主仓集成层 [PP-147 · #35](https://github.com/lanxinova/smart-power-plant/pull/35) · `7f4688dc9e13a1059c11a58ee6ae6475f87a0500` · [证据](logs/2026-12-22-PP-147-portal.md)。

各项目的 AI 交接入口见 [逐项目清单](../AI-HANDOFF.md)。
AI 跨模型导入从 [AI-IMPORT.md](../AI-IMPORT.md) 开始。固定源码快照及验证见 [PP-127](logs/2026-11-30-PP-127-ai-import.md)。
制水管理离线分析首版已交付，覆盖虚构拓扑、班次状态、水量平衡、同工况相对渗透率与单位产水直接成本。后续按需评审数据库、权限和网页。[PP-126 验收记录](logs/2026-11-30-PP-126-water.md)

化学专项 PP-122 至 PP-125 已合并。[固定提交、验证与边界](logs/2026-11-30-PP-122-chemistry.md)。制水管理保留在路线图；askdoc 暂停迭代。

核对：2026-10-29 UTC。代码基线记录各模块最后已验证的业务发布；单独加入接续指令不改变原业务证据。本批设备采购/联动与安全接收已升级；接续工具/煤质/能效等保留各自固定验收证据，文档提交另记。

| 仓库 | 默认分支 | 代码基线 | 接续入口 |
|---|---|---|---|
| [smart-power-plant](https://github.com/nizuowanzhenbang/smart-power-plant) | `main` | [`5af33d2f3a97`](https://github.com/nizuowanzhenbang/smart-power-plant/commit/5af33d2f3a974cf0bfad54766a8bb2650cb76c18) | [已接入 `b2b30735f27c`](https://github.com/nizuowanzhenbang/smart-power-plant/commit/b2b30735f27c99666286a0f00a16647147deb5f0) |
| [equipment-inspection](https://github.com/lanxinova/equipment-inspection) | `main` | [`847be6710447`](https://github.com/lanxinova/equipment-inspection/commit/847be67104478cf79e58f12a0dfa98071346f9b5)；[PP-138 校准工作台与E2E](logs/2026-12-01-PP-138-predictive-ui.md)；[PP-070 预测校准证据](logs/2026-12-01-PP-070-risk-calibration.md) | [已接入 `8047049bb315`](https://github.com/nizuowanzhenbang/equipment-inspection/commit/8047049bb3158959172edc5a7148dd5f35be4217) |
| [coal-quality-monitor](https://github.com/lanxinova/coal-quality-monitor) | `main` | [`bca3cea5d4a6`](https://github.com/lanxinova/coal-quality-monitor/commit/bca3cea5d4a6030b36c6d5b852f36ae7d52e639b)；[PP-132 采制样链记录](logs/2026-12-01-PP-132-samples.md)；[PP-020 证据](evidence/2026-10-11-coal-quality-contract.md) | [已接入 `e527426b9816`](https://github.com/nizuowanzhenbang/coal-quality-monitor/commit/e527426b9816d3843886dd9cd6b7629b2661e8ad) |
| [coal-transport-monitor](https://github.com/nizuowanzhenbang/coal-transport-monitor) | `main` | [`357de14ac550`](https://github.com/nizuowanzhenbang/coal-transport-monitor/commit/357de14ac5506e131acd15698989f352e4f1e9e2) | [已接入 `9ad9a0ba94cf`](https://github.com/nizuowanzhenbang/coal-transport-monitor/commit/9ad9a0ba94cf79838365387f97d95059b0b3b491) |
| [fuel-procurement](https://github.com/nizuowanzhenbang/fuel-procurement) | `main` | [`db6bfd756ea1`](https://github.com/nizuowanzhenbang/fuel-procurement/commit/db6bfd756ea1f110080caac0a0e3235f17a07cb8) | [已接入 `fe025025b6c0`](https://github.com/nizuowanzhenbang/fuel-procurement/commit/fe025025b6c039992fba49b94ea957044b13ab6a) |
| [coal-yard-management](https://github.com/lanxinova/coal-yard-management) | `master` | [`343bb669739f`](https://github.com/lanxinova/coal-yard-management/commit/343bb669739f7a6bf68df89de4102e475e6e6ac2)；[PP-136 稳燃与NOx耦合](logs/2026-12-01-PP-136-blend-combustion.md)；[PP-134 预测与防二次扣账](logs/2026-12-01-PP-134-yard-forecast.md) | [已接入 `d2a2aa569dd2`](https://github.com/lanxinova/coal-yard-management/commit/d2a2aa569dd2637263fc42c58ba2a903236e1796) |
| [plant-safety](https://github.com/lanxinova/plant-safety) | `main` | [`08a34543f87a`](https://github.com/lanxinova/plant-safety/commit/08a34543f87a86651e898c315749df59c6ee3e8e)；[PP-133 燃料风险核查](logs/2026-12-01-PP-133-fuel-safety.md)；[PP-041证据](evidence/2026-10-14-procurement-safety.md) | [已接入 `b8a1c05a4f39`](https://github.com/nizuowanzhenbang/plant-safety/commit/b8a1c05a4f39fe5e3e56741bed6cd7d0f27f6dd0) |
| [emission-monitoring](https://github.com/nizuowanzhenbang/emission-monitoring) | `master` | [`f8384855e957`](https://github.com/nizuowanzhenbang/emission-monitoring/commit/f8384855e957196e22eac9787c84376011d8ac9c) | [已接入 `eefab6262450`](https://github.com/nizuowanzhenbang/emission-monitoring/commit/eefab6262450ba26d7192dbfc317b3bba2a9380e) |
| [coal-unit-efficiency](https://github.com/lanxinova/coal-unit-efficiency) | `master` | [`f6f4e7dfe65a`](https://github.com/lanxinova/coal-unit-efficiency/commit/f6f4e7dfe65a8cf235cb0cdc9a75157d8854c87d)；[PP-139 协同与归因工作台](logs/2026-12-01-PP-139-dispatch-outcome-ui.md)；[PP-090 执行反馈闭环](logs/2026-12-01-PP-090-outcome-feedback.md)；[PP-080 经营协同决策](logs/2026-12-01-PP-080-economic-dispatch.md) | [已接入 `39180dc6eed8`](https://github.com/nizuowanzhenbang/coal-unit-efficiency/commit/39180dc6eed80b5d8392641e03f72f3c60fe6ae3) |
| [gas-fuel-metering](https://github.com/lanxinova/gas-fuel-metering) | `main` | [`75cef1ce8f81`](https://github.com/lanxinova/gas-fuel-metering/commit/75cef1ce8f8127401161e12deba60daa4c1537a8)；[PP-143 导出前端](logs/2026-12-01-PP-143-gas-export-ui.md)；[PP-140 燃气热值血缘导出](logs/2026-12-01-PP-140-141-gas-lineage.md) | [已接入 `bba7b57086ff`](https://github.com/nizuowanzhenbang/gas-fuel-metering/commit/bba7b57086ff5854cd128d4c5415167a379ef0c9) |
| [gas-turbine-performance](https://github.com/lanxinova/gas-turbine-performance) | `main` | [`0057494a682a`](https://github.com/lanxinova/gas-turbine-performance/commit/0057494a682a559e015c4601bfd1d9b28eb9e6b9)；[PP-142 验签试算前端](logs/2026-12-01-PP-142-gas-preview-ui.md)；[PP-141 血缘试算与燃机出力接口](logs/2026-12-01-PP-140-141-gas-lineage.md) | [已接入 `3da515e6e5fa`](https://github.com/nizuowanzhenbang/gas-turbine-performance/commit/3da515e6e5fab29b70b217006e7c6f6afe74ffa1) |

总览根目录与全部 10 个业务仓库已接入入口；11 个远端文件按接入提交复读并与模板逐字比较一致。记录在 [集成证据](evidence/2026-10-10-memory-integration.md)。

`gas-emission-monitoring` 不计为已交付业务模块：旧记录为空，本轮没有重新验收该仓库；未来有实际工作时接入入口并核对状态。

安全升级说明另行合并a972bd8（PR5），业务逻辑基线不变。

## 更新原则

代码发布后更新业务基线；只改进度指令时记录文档接入 SHA，保留业务证据的原始固定版本。不要只依靠默认分支名作为长期验收证据。

燃料专业五仓既有升级（`PP-121`、`PP-130`、`PP-132`、`PP-133`、`PP-134`）已全部合并且通过默认分支 CI；三个拟建仓库规划见 [PP-120 设计评审稿](plans/PP-120-fuel.md)。

## PP-121 交付版本

askdoc [PR 1](https://github.com/lanxinova/askdoc/pull/1) 提供本地版本库；equipment-inspection [PR 18](https://github.com/lanxinova/equipment-inspection/pull/18) 提供路线绑定、生成时快照和历史查看。[跨仓验收](logs/2026-11-30-PP-121-clauses.md)
