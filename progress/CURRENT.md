# 当前工作与接续

## 2026-12-22 · PP-153 至 PP-156 已合并

[PP-153 至 PP-156 · #38](https://github.com/lanxinova/smart-power-plant/pull/38) · `feat/pp153-156-operations` · `e43181966ca6e2443f6f3ee06a7ca3b4f840f10e` · [验收记录](logs/2026-12-22-PP-153-portal.md)。报警事件与确认、中文指标检索、一小时成本比选和联合验收。只使用模拟数据和本地测点检索，未调用外部大模型；报警关联不作根因结论，成本差额不是现场实绩。 下一步可在仿真环境测试多批次映射与不同机组，不要以固定演练替代现场验证。

## 2026-12-22 · PP-151 至 PP-152 已合并

[PP-151 至 PP-152 · #37](https://github.com/lanxinova/smart-power-plant/pull/37) · `feat/pp151-152-integration` · `361fcf37543e378e5a731271be0c425e525af5b7` · [验收记录](logs/2026-12-22-PP-151-portal.md)。燃煤与燃气自动试算和一键部署。固定演练样例，包含 12 个 API 和一个门户，未启动原独立前端，未接现场。 接续 PP-153 至 PP-156 运行分析和验收。

## 2026-12-22 · PP-148 至 PP-150 已合并

[PP-148 至 PP-150 · #36](https://github.com/lanxinova/smart-power-plant/pull/36) · `feat/pp148-150-telemetry` · `c42b74a87e91198ed025d83486a746c597913d49` · [验收记录](logs/2026-12-22-PP-148-portal.md)。驾驶舱、测点字典、连续仿真和按时刻回放。仿真按 UTC 时间重算，只读场景不改变业务数据库。 接续 PP-151 双线流转和 PP-152 部署。

## 2026-12-22 · PP-147 已合并

[PP-147 · #35](https://github.com/lanxinova/smart-power-plant/pull/35) · `feat/pp147-portal` · `7f4688dc9e13a1059c11a58ee6ae6475f87a0500` · [验收记录](logs/2026-12-22-PP-147-portal.md)。统一登录和十二专业只读汇总。门户限制专业范围，独立系统的编辑审批仍需原账号。 接续驾驶舱与连续仿真。

## 2026-12-22 · 全厂集成批次（初始范围，已完成）

按用户要求从 PP-147 起顺序推进，认领以 SESSION.json 为准。codex-20261222-01a29d84 于 11:34 UTC 在 lanxinova/smart-power-plant 的 feat/pp147-portal 开始核查门户与认证。基线 0c2e510，PP-146 涉及的五个业务 PR 及主仓 #33 已核实合并。

## 2026-12-01 · 第七批：燃气双仓全栈血缘工作台（PP-142 / PP-143）与双条线跨仓契约自动化 CI（PP-144）

- **PP-142（已合并）**：[燃机性能 PR #4](https://github.com/lanxinova/gas-turbine-performance/pull/4)（`0057494a682a559e015c4601bfd1d9b28eb9e6b9`）交付 `/lineage-preview` 前端工作台（`GasLineagePreview.tsx`），支持粘贴上游 `gas-metering-lineage/v1` JSON 或使用合法/篡改预设，直观展示 `SHA-256` 验签、422 拦截、ISO 2314 与联合循环试算及沃泊/检定提醒；两项 CI 通过。[验收记录](logs/2026-12-01-PP-142-gas-preview-ui.md)
- **PP-143（已合并）**：[燃气计量 PR #8](https://github.com/lanxinova/gas-fuel-metering/pull/8)（`75cef1ce8f8127401161e12deba60daa4c1537a8`）交付 `/lineage-export` 前端工作台（`LineageExportPage.tsx`），支持挑选 `VALID` 计量与色谱读数、配置时区与时间依据、查看双单位/标况/检定快照并一键复制规范 JSON 衔接燃机性能系统；两项 CI 通过。[验收记录](logs/2026-12-01-PP-143-gas-export-ui.md)
- **PP-144（已合并）**：[主仓 PR #30](https://github.com/lanxinova/smart-power-plant/pull/30)（`1752bda29cb85c64d5c75a9e9834400f716e88f0`）交付 `scripts/verify_cross_plant_contracts.py`、`tests/test_cross_plant_contracts.py` 与 `.github/workflows/cross_plant_contracts.yml`，将燃煤条线与燃气条线的核心摘要、单位折算、热输入守恒及干扰置零契约纳入统一自动化 CI 回归。[验收记录](logs/2026-12-01-PP-144-cross-plant-contracts.md)
- **当前状态**：`SESSION.json` 已释放，共 **42 条**发布记录录入 `RELEASES.json`，燃煤与燃气双条线均已形成“上游导出 -> 验签试算 -> 前端工作台 -> 自动化契约 CI”完整闭环（仍严格保持离线模拟与非现场 DCS/AGC/结算边界）。

## 2026-12-01 · 第六批：预测校准前端（PP-138）、经营协同与归因前端（PP-139）及燃气条线跨仓血缘联调（PP-140 / PP-141）

- **PP-138（已合并）**：[设备 PR #22](https://github.com/lanxinova/equipment-inspection/pull/22)（`847be67104478cf79e58f12a0dfa98071346f9b5`）将 `PP-070` 预测校准与零泄漏回测接入 `PredictiveMaintenance.tsx`，显式披露未校准启发式排序口径，提供基线对比表、ECharts 分箱可靠性曲线及三类合成演练预设；前端单测 24/24、构建、审计 0 漏洞及五项远端 CI（含真实 Chromium `compose-browser` 端到端验收）全部通过。[验收记录](logs/2026-12-01-PP-138-predictive-ui.md)
- **PP-139（已合并）**：[能效 PR #12](https://github.com/lanxinova/coal-unit-efficiency/pull/12)（`f6f4e7dfe65a8cf235cb0cdc9a75157d8854c87d`）交付 `/dispatch` 经营协同情景比选页（`DispatchCompare.tsx`，支持负电价/检修窗口/爬坡约束编辑与违约拦截展示）及 `/optimization` 执行归因与失败复盘面板（`Optimization.tsx`，严格分列预测与归因实测收益，支持已采纳建议 UUID 幂等验证）；本地构建与三项远端 CI（含 PostgreSQL 16）全部通过。[验收记录](logs/2026-12-01-PP-139-dispatch-outcome-ui.md)
- **PP-140 / PP-141（已合并）**：[燃气计量 PR #7](https://github.com/lanxinova/gas-fuel-metering/pull/7)（`88b12321bfaaf82d45d5681c23710991e4a3dcdb`）与 [燃机性能 PR #3](https://github.com/lanxinova/gas-turbine-performance/pull/3)（`6012943a2227c49dbb27d2196b3fb93dae4a0bc0`）打通 `gas-metering-lineage/v1` 双单位/标况/时间差/检定快照/`SHA-256` 摘要跨仓契约与零落库 ISO 2314 / 联合循环情景试算，并补齐燃机 `turbine-output` 跨系统接口；两仓 112/110 项测试、真实双应用端到端联调与双方 CI 全部通过。[验收记录](logs/2026-12-01-PP-140-141-gas-lineage.md)
- **当前状态**：`SESSION.json` 已释放，共 **39 条**发布记录录入 `RELEASES.json`（覆盖燃煤、煤场、煤质、设备、安全、化学与燃气全部核心业务仓），所有交付保持模拟/离线边界，不涉及现场 DCS/SIS/AGC 或贸易结算系统。

## 2026-12-01 · 第五批：设备故障预测校准（PP-070）、电价负荷检修燃料协同（PP-080）与燃烧建议效果归因反馈（PP-090）

- **PP-070（已合并）**：[设备 PR #21](https://github.com/lanxinova/equipment-inspection/pull/21)（`9a1755a85a74b1fb88b6814e18facbb42c97b7fa`）显式标注既有 90 天风险排序为未校准启发式得分，交付基于数据库历史记录的时间顺序零泄漏回测（`POST /api/predictive/backtest`）、先验/未校准基线对比及 Platt 概率校准（`POST /api/predictive/calibrate`，含 `Brier`/`BSS`/`ECE`/`ROC-AUC`、可靠性分箱与退化保护），同步将 `react-router-dom` 升级至 `7.18.7`；五项 PR CI（含 PostgreSQL 16、安全契约与 Compose 浏览器）与四项 `main` CI 全部通过。[验收记录](logs/2026-12-01-PP-070-risk-calibration.md)
- **PP-080（已合并）**：[能效 PR #10](https://github.com/lanxinova/coal-unit-efficiency/pull/10)（`532bec1a109e66ae4d677ba5678bbef5b04c64b3`）交付 `POST /api/dispatch/scenarios/compare` 可解释离线协同决策接口，在同一分时电价（支持峰谷/负电价）、出力上下限、滑坡速率、检修停机窗口、启停成本与部分负荷热耗率惩罚约束下对比多个调度/燃料情景，自动拦截违约方案并标注非 AGC 边界；三项 CI（含 PostgreSQL 16）通过。[验收记录](logs/2026-12-01-PP-080-economic-dispatch.md)
- **PP-090（已合并）**：[能效 PR #11](https://github.com/lanxinova/coal-unit-efficiency/pull/11)（`e6e4f5fdcbc836a71fd7c44582a4bd06241c4c61`）交付 `OptimizationOutcome` 持久台账与 `POST /api/optimization/{sugg_id}/verify-outcome`、`GET /api/optimization/feedback-summary` 闭环接口，实现负荷/煤质漂移干扰控制（超限归因收益置零）、预测与实测收益严格分列、负收益劣化入复盘与灵敏度重校准提示；本地 191 项及三项远端 CI（含 PostgreSQL 16）全部通过。[验收记录](logs/2026-12-01-PP-090-outcome-feedback.md)
- **当前状态**：`SESSION.json` 已释放，共 **35 条**发布记录录入 `RELEASES.json`，路线图阶段 3/4/5 核心离线原型能力（`PP-070`/`PP-080`/`PP-090`）已全部交付并入账。全项目仍保持合成/模拟数据与离线辅助决策边界，未接入现场 DCS/SIS、AGC 或真实现货结算系统。

## 2026-12-01 · 第四批：跨仓批次消耗血缘（PP-135）、稳燃与氧量/NOx 六维配煤（PP-136）及制水管理工作台（PP-137）

- **PP-135（已合并）**：[能效 PR #9](https://github.com/lanxinova/coal-unit-efficiency/pull/9)（`3a37464610bb5ada15c6755738edfabea5a3051e`）交付 `yard-accounting/v1` 出场单 FIFO `SHA-256` 验签、多批次吨数加权热值自动折算试算（保留非炉前直测边界）及机组负荷分区建议氧量/稳燃 `Vdaf` 窗口，三项 CI（含 PostgreSQL 16）通过。[验收记录](logs/2026-12-01-PP-135-consumption-lineage.md)
- **PP-136（已合并）**：[煤场 PR #11](https://github.com/lanxinova/coal-yard-management/pull/11)（`343bb669739f7a6bf68df89de4102e475e6e6ac2`）打通干燥无灰基挥发分（`Vdaf`）稳燃下限、燃煤能效负荷氧量窗口与环保 `6%` 基准氧 `NOx` 排放限值的六维配煤联合决策，前端同步升级，三项 CI（含 PostgreSQL 16）通过。[验收记录](logs/2026-12-01-PP-136-blend-combustion.md)
- **PP-137（已合并）**：[主仓 PR #24](https://github.com/lanxinova/smart-power-plant/pull/24)（`f04ddd9870b901f5fc2ccee9dd4be677766774ae`）将制水管理升级为带 SQLite/PostgreSQL 双库迁移、四角色权限、膜相对渗透率与回收率异常复核闭环、前端趋势看板及容器化 PostgreSQL 端到端验收的完整子服务，同时保持离线 `analysis.py` 兼容。[验收记录](logs/2026-12-01-PP-137-water-workbench.md)
- **当前状态**：`SESSION.json` 已释放，共 **32 条**发布记录录入 `RELEASES.json`。后续可探索 `PP-070` 设备故障预测校准、`PP-080` 电价—负荷—检修—燃料经营协同或 `PP-090` 建议执行效果归因反馈。

## 2026-12-01 · 第三批：燃料专业三项能力收官（PP-132 采制样交接链、PP-133 燃料风险幂等转隐患、PP-134 煤场滚动预测与防二次扣账）

- **PP-132（已合并）**：[煤质 PR #9](https://github.com/lanxinova/coal-quality-monitor/pull/9)（`bca3cea5d4a6030b36c6d5b852f36ae7d52e639b`）交付采样→制样→交接单调流转链、化验样品关联及设备检定状态快照冻结（离线保持 `UNKNOWN`），三项 CI 通过。[验收记录](logs/2026-12-01-PP-132-samples.md)
- **PP-133（已合并）**：[安全 PR #8](https://github.com/lanxinova/plant-safety/pull/8)（`08a34543f87a86651e898c315749df59c6ee3e8e`）交付燃料作业风险与措施适用性/证据核查、未落实措施并发与重复提交幂等转隐患（仅生成一项）及复核销号后从措施反查整改记录，三项 CI（含 PostgreSQL 16）通过。[验收记录](logs/2026-12-01-PP-133-fuel-safety.md)
- **PP-134（已合并）**：[煤场 PR #10](https://github.com/lanxinova/coal-yard-management/pull/10)（`0f1f07cf80fa7a318f7e801327376eb568e4b6e1`）交付按期初多批次库存与模拟到货/日耗的滚动库存预测（标注假设与缺数、支持零消耗与断档预警）及只读引用既有出入库单的防二次扣账作业记录，保留 `PP-060` 四维配煤能力，三项 CI（含 PostgreSQL 16）通过。[验收记录](logs/2026-12-01-PP-134-yard-forecast.md)
- **当前状态**：`SESSION.json` 已释放；`PP-120` 规划的五个既有仓库升级项已全部合并且录入 `RELEASES.json`。后续可推进 `PP-126` 制水持久化台账、`PP-060` 稳燃与 NOx 耦合寻优或 `PP-050` 实际批次消耗核查。

## 2026-12-01 · 第二批：PP-130 检定提醒去重、PP-060 净烟气 SO₂ 校核与 PP-131 真实截图演示

- **PP-130（已合并）**：[设备 PR #20](https://github.com/lanxinova/equipment-inspection/pull/20)（`cacc7515e00bf64b2572bee44aa2ce7fb5421866`）交付 `0007_calibration_reminders` 迁移、行锁阶段去重提醒与续期闭环，已录入 `RELEASES.json`。[验收记录](logs/2026-12-01-PP-130-calibration.md)
- **PP-060 排放子单元（已合并）**：[煤场 PR #9](https://github.com/lanxinova/coal-yard-management/pull/9)（`d441abbd3723c329c0d15741f70ccfb00ec7f0d4`）完成 `6%` 基准氧净烟气 `SO₂` 折算排放校核与环保标准核验，形成“库存 + 热值 + 7000 大卡标煤单价 + 净烟气 SO₂”四维配煤比选。[验收记录](logs/2026-12-01-PP-060-emission.md)
- **PP-131（已合并）**：采集真实前后端高清运行截图并上线 [作品站 PR #6](https://github.com/lanxinova/lanxinova.github.io/pull/6)（`e409cf188574a92c351ba8b31314ce2859d5bce5`），更新主仓实拍图与新版 `docs/DEMO.md`。当前 `SESSION.json` 已释放；后续可继续燃料采制样交接链（`PP-120` 第 3 项）、制水持久化台账（`PP-126` 后续）或锅炉稳燃/NOx 寻优。[记录](logs/2026-12-01-PP-131-screenshots-demo.md)

## 2026-12-01 · PP-060 成本子单元与 PP-129 求职门面升级

- **PP-060 同口径燃料成本比较（已合并）**：[煤场 PR #8](https://github.com/lanxinova/coal-yard-management/pull/8) 已合并至 `master`（`117f862b68d85ecae97fc2040f93f25d3edc679a`），支持统一税费/交货口径单价声明、燃料采购订单单价防伪核验、原煤吨价与 `7000 kcal/kg` 标煤单价精确比选及前端比价页；本地 64 项、前端构建与候选/master 三项 CI（含 PostgreSQL 16）通过。下一单元衔接燃烧与排放多约束比较。[验收记录](logs/2026-12-01-PP-060-cost.md)
- **PP-129 求职门面、交互演练台与源码拆解（已交付）**：[作品站 PR #5](https://github.com/lanxinova/lanxinova.github.io/pull/5)（`693d188d35ea99da87f97ac27e182c461ab6c474`）上线零后端依赖的交互式故障演练台（Outbox 丢回执、盘点并发 409、标煤比价算账、采样 UTC 规则冻结）；主仓更新旗舰 [README.md](../README.md) 与 [核心源码通关手册](docs/INTERVIEW-CODE-WALKTHROUGH-20261201.md)。[本轮记录](logs/2026-12-01-PP-129-portfolio-makeover.md)

制水管理离线分析首版已交付，覆盖虚构拓扑、班次状态、水量平衡、同工况相对渗透率与单位产水直接成本。后续按需评审数据库、权限和网页。[PP-126 验收记录](logs/2026-11-30-PP-126-water.md)

化学专项 PP-122 至 PP-125 已合并。[固定提交、验证与边界](logs/2026-11-30-PP-122-chemistry.md)。制水管理按照 PP-126 接续；askdoc 暂停迭代。


## PP-121 条款追溯 · 2026-11-30

PP-121 已交付本地版本化条款与点检任务快照。两版虚构条款在两份完成任务中保持各自的版本、页码和文字。下一单元从设备周期维护与检定到期提醒开始。[验证与边界](logs/2026-11-30-PP-121-clauses.md)

## PP-060 化验来源 · 2026-11-30

配煤比较可按人工声明的入场批次关联读取入厂化验，校验批次、化验 ID、单位和基准，以同记录水分折算收到基硫分。下一单元比较同口径燃料成本。[验收记录](logs/2026-11-30-PP-060-lab.md)

## 2026-11-30 · PP-060 配煤比较

同机组等吨数配煤比较已合并至煤场 master。两方案共用一次库存读取，校验库存、加权热值和硫分。下一单元关联化验来源与基准，随后扩展成本比较。[验收记录](logs/2026-11-30-PP-060-blend.md)

## 2026-11-29 · PP-059 已交付

煤场 [PR #5](https://github.com/lanxinova/coal-yard-management/pull/5) 已合并至 master（2c130d7）。盘点提交后库存变动会使旧单失效；按千分吨分摊并保护并发出入库。本地 58 项通过，候选及 master 的后端、前端、PostgreSQL 检查均通过。 下一步为 PP-060，在同一库存和煤质输入下比较两个配煤情景。[本轮记录](logs/2026-11-29-PP-059-stocktake.md)

## PP-106 数智化协作文案（已合并）

2026-11-06（北京时间）：用户要求移除可通用的工具品牌表述，并要求核验后立即修改。总览及 10 个业务仓库的文案修改均已合并；原业务语义、必要的技术文件名、配置和历史标识保留。候选 PR 的 GitHub 检查全部通过；总览离线检查及 25 项接续测试通过。个人展示网站未发现相关名称。详情见[本轮记录](logs/2026-11-06-PP-106-wording.md)。原 PP-059 后续任务保持不变。

更新：2026-10-29 UTC。PP058煤场PR2/ccc6f7e已交付；PP059数量子单元PR3/551a0b8已合并，master三项CI通过，PP059盘点和并发保护仍进行中；SESSION已释放。下列旧批次段落为历史记录。

- PP-042：[安全PR5](https://github.com/nizuowanzhenbang/plant-safety/pull/5)，a972bd8；备份/维护窗口/统一切换与恢复说明。候选/main三项CI成功，未执行实际恢复演练。
- PP-031/043：[设备PR16](https://github.com/nizuowanzhenbang/equipment-inspection/pull/16)，09ee584；采购余量和日常联动原因。本地后端366通过248环境跳过，前端18/构建/audit0，收货4+原因1真实浏览器通过；候选五项成功，main五项CI成功。
- PP-051：[能效PR3](https://github.com/nizuowanzhenbang/coal-unit-efficiency/pull/3)，974d526；带来源血缘、显式批次/机组/时间关联的热值适配与真实能效算法情景预览。完整146通过，候选/master两项CI成功。PP-050总体仍进行中，不包含持久映射、来源导出或实际入炉消耗证明。
- 唯一独立审查无阻塞，日期极值Minor登记PP-052。详细[本批证据](evidence/2026-10-28-visibility-coal-preview.md)与[日志](logs/2026-10-28-batch-01.md)。

## 用户当前学习重点：面试问答

PP-101 已交付[从零开始的面试问答手册](docs/INTERVIEW-ANSWER-GUIDE.md)，[PR #15](https://github.com/nizuowanzhenbang/smart-power-plant/pull/15)，合并971d2d8415111a51258829839205875edccde046；候选progress CI通过。用户表示不熟悉面试准备方法；后续先从简单业务例子出发，一次教一个问题、让用户用自己的话复述，再按其实际理解追问。个人贡献、AI参与和现场经验只能按用户真实经历填写，不能虚构。用户主动学习/面试问题优先；若转回开发，按下一批入口接续PP057。

## 2026-10-28 继续批次

执行者 codex-20261028-next。PP053：[能效PR5](https://github.com/nizuowanzhenbang/coal-unit-efficiency/pull/5)，4edc72a；33项目标测试通过，临时移除UTC校验8个用例均失败，独立审查无问题；已合并30e8e6a，master CI通过。

PP054：[煤质PR5](https://github.com/nizuowanzhenbang/coal-quality-monitor/pull/5)，已合并1973c4a；配置来源实例、操作者明确声明时区及依据，从入厂化验导出measurement。完整213通过；合成记录的实际煤质API输出经独立能效API预览，4000 kcal/kg得16747.2 kJ/kg。审查两项边界已先失败后修复；候选及main CI均成功；来源及时间声明真实性依操作者核实，不自动识别模拟记录，不证明入炉。第一动作：PP055实现跨系统持续回归，再继续持久关联设计。

## 2026-10-29 批次

PP055：[煤质PR6](https://github.com/nizuowanzhenbang/coal-quality-monitor/pull/6)，候选a8e378a。独立进程实际导出与能效预览、来源/基准错配与不写快照，固定能效30e8e6a；本地契约通过、煤质完整213通过。审查指出应独立断言来源/时间，模拟错误来源先失败后修复，候选CI进行中。固定版本与人工时区依据边界保留。

PP055煤质PR6已合并308b3ba，候选与main三项CI全部成功；已签收。

PP056：[能效PR6](https://github.com/nizuowanzhenbang/coal-unit-efficiency/pull/6)，已合并81233d8；情景关联持久化并按ID预览。独立审查指出NUL与非法Unicode导致500及机组编号约束不一致，先失败后修复；SQLite完整167通过，隔离PostgreSQL10通过含并发/分页；按来源和批次分页查回，分页非一致快照需刷新。候选及master的backend/frontend/scenario_postgresql三项均成功。未验证现场升级，不能把声明当实际入炉证明。当前已release，SESSION无活动认领。

## 最近已交付

- PP-030采购四单元、PP-040可靠发送：[设备PR #15](https://github.com/nizuowanzhenbang/equipment-inspection/pull/15)，固定业务2312540c6d4c85ac0b921100937476067f87a506。完整608后端（SQLite/真实PostgreSQL/真实两应用）、前端18/构建、ruff/依赖/interview_demo通过。固定候选和该main的backend/postgresql/frontend/safety_contract/compose-browser五项成功；PG CI已包含根目录发送恢复回归。
- PP-041原子接收/内容冲突/三入口共用编号：[安全PR #4](https://github.com/nizuowanzhenbang/plant-safety/pull/4)，固定业务6f12503f00fdd485a55e737f17d08e8ff8b833f0。完整119通过/1刻意跳过（PG外键阻止的人工损坏映射，SQLite实际覆盖），固定候选/main三项CI成功。安全先发布，设备随后发布。
- 三任务分别保存真实merged/release，8条RELEASES记录范围在线核验；接续工具本轮完整25项通过。唯一整批审查3个Important先失败后单轮修正，3个Minor延期；无第二次审查。[完整证据/裁定与成本](evidence/2026-10-14-procurement-safety.md)、[批次日志](logs/2026-10-12-batch-01.md)、[第三次冷恢复实录](docs/RECOVERY-EXERCISE-20261013.md)均已保存。

最终中央快照bb01d8558737e6e8c526ff4c7b97c28be66f401a已实际按同一SHA复读9文件并resume一致，Progress checks38631234716成功；后续签收日志提交不改变交付状态。

代码与文档签收SHA分开：安全aed22d6最新文档main CI成功；设备55a3275关闭计划，最新文档质量CI38630239143四项成功；业务发布2312540五项成功。文档与业务索引不混用。

PP-100另一会话[面试讲解卡](docs/INTERVIEW-CARDS-20261014.md)/[前沿与国产设计](docs/INTERVIEW-TECH-ROADMAP-20261014.md)已通过[PR #14](https://github.com/nizuowanzhenbang/smart-power-plant/pull/14)、固定文档5f6e6ebb9724e6c7ef13ac3c4104cf730c237e06交付并释放。其旧候选描述是当时快照；未实施RAG、基础模型、联合优化或国产部署。成果与[日志](logs/2026-10-14-PP-100-interview.md)保留。

## 当前后续：PP-052

执行者 codex-batch-20261028-02；能效分支 fix/coal-preview-date-boundaries-20261028，开始2026-10-28 UTC。PR4已合并c604b0276dd0e0c74f3fc68f36e593b027d8b420；四字段上下日期越界先复现失败再修复，合法跨日通过，完整155通过，独立审查无阻塞，候选CI通过，master CI通过。审查Minor：测试只断言422，部分用例可能因其他时间规则拒绝，需将字段位置/消息断言与可表示极值另列后续。

## 下一批第一动作

PP057已完成，本轮签收状态见[日志](logs/2026-10-29-PP-057-time-evidence.md)及SESSION。能效PR7与煤质PR7联合验证时间依据持久化与关联预览，默认分支CI已验收。从PP050继续核查煤场/运行系统的实际批次消耗证据：哪些记录证明某批煤在何时、以多少数量进入哪台机组。先固定源码核查数据来源及缺口，再决定新增事实模型；不得把情景声明自动升级为实际入炉事实。PP060联合决策仍待该业务口径明确。

## 默认跳过与恢复

PP-001/002/003/004/005/010/020和本批030/040/041/100已交付；设备库存/收货重放/盘点、煤质运输/非有限输入/单位、安全归属/期限、能效时间留出保护默认不重做。此前固定发布与证据保留于SUMMARY/REPOSITORIES。[上一批证据](evidence/2026-10-11-continuity.md)、[煤质证据](evidence/2026-10-11-coal-quality-contract.md)是历史记录，不冒充本轮重新跑煤质/能效。

删除聊天不删除已推送代码/进度；三个实际冷恢复识别了接续任务。新环境按[SETUP](docs/SETUP.md)接入，再按[AUTOMATION](docs/AUTOMATION.md)认领/保存/释放。任意未接入或无权限环境需恢复连接；没有启动无人值守模型开发服务。只证明版本化原型与明确故障契约，未验收现场、性能、任意数据库篡改恢复或跨库exactly-once。

## PP-057 本轮认领

执行者 codex-time-evidence-20261029；2026-10-29 UTC；能效分支 feat/coal-time-evidence-20261029。保存不可变测量与操作者时区声明，通过记录ID与已有情景关联预览；随后升级双应用契约。

本轮PP057已释放，最终证据见对应日志；早前手工认领段落仅为历史。

## 本轮PP050来源核查
执行者codex-consumption-20261029；2026-10-29 UTC；smart-power-plant分支docs/consumption-discovery-20261029。先核查煤场与能效来源，再交付煤场账面出场证据导出。

PP050来源核查已保存，转PP058；执行者codex-consumption-20261029，2026-10-29 UTC，煤场分支feat/stockout-evidence-20261029。第一动作：真实API测试先复现缺失导出端点，再实现只读校验。

PP058煤场PR2/ccc6f7e已合并，候选三项CI通过，master运行中。现转PP059：codex-consumption-20261029，fix/yard-quantity-validation-20261029，先完成数量输入保护；并发和FIFO守恒仍须后续，不因输入校验完成而关闭PP059。

本轮PP058已交付，PP059数量子单元已合并、整体仍进行中；下一步按[下一批入口](plans/NEXT-BATCH.md)处理盘点守恒、陈旧盘点及全入口并发。

## PP102 个人网站项目展示（已交付）

执行者codex-site-showcase-20261103；2026-11-03 UTC；网站仓库nizuowanzhenbang/nizuowanzhenbang.github.io，分支feature/smart-power-plant-showcase-20261103。网站PR1/c88aefb已合并，Pages部署成功并核验线上内容；新增项目卡片和介绍文章，保留并标注模板示例。PP059并发/盘点工作保持待续。

## PP103 首页可见性修复（已交付）

执行者codex-site-visibility-20261103，2026-11-03 UTC；网站分支fix/power-plant-home-visibility-20261103。用户反馈未看到项目；检查发现首屏不显示电厂内容，静态资源缓存最长600秒。首页首屏项目标题与入口、版本化资源已修复；PR2/15d1903合并，Pages部署和线上内容核验成功。

## PP104 求职技术作品页（已交付）

执行者codex-technical-portfolio-20261103；2026-11-03 UTC，网站分支feat/power-plant-technical-showcase-20261103。用户希望面试展示中讲清技术，网站PR3/10587a2合并上线；作品页包含项目架构、四个案例、验证证据及真实边界，Pages与桌面/手机验证通过。PP059继续保留待续。

## PP105 技术作品页 GitHub 入口（已交付）

执行者codex-portfolio-links-20261103，2026-11-03 UTC；网站分支fix/portfolio-github-links-20261103。用户反馈找不到对应GitHub链接；网站PR4/19c8ece已合并并上线；每个案例有醒目的仓库和固定版本源码按钮，10仓库及8源码链接核验。PP059保持待续。

燃料专业五仓既有升级（`PP-121`、`PP-130`、`PP-132`、`PP-133`、`PP-134`）已全部合并且通过默认分支 CI；三个拟建仓库规划保留在 [PP-120 设计评审稿](plans/PP-120-fuel.md)。
## 2026-12-02 双线 API 联调

PP-145 已验证燃煤三仓和燃气双仓的上游导出、下游试算及拒绝场景。燃气计量出力回读路径已修复并合并。[本轮实测](logs/2026-12-02-PP-145-cross-repo.md)

## 2026-12-02 五仓浏览器验收

PP-146 在独立 Docker 网络中用 Chrome 实测两条业务线，核对页面导出、试算和性能记录回读。[验收记录及五个业务 PR](logs/2026-12-02-PP-146-browser.md)
