# 当前摘要

本轮 PP-147 至 PP-156 已合并。主仓根目录运行 `python -m portal.deploy.stack`，按提示设置 operator 本机密码并访问 http://127.0.0.1:18860 。入口覆盖十二个专业汇总和五个运行分析页面，数据均为演示样本或模拟器生成值。

[PP-153 至 PP-156 · #38](https://github.com/lanxinova/smart-power-plant/pull/38) 已合并。报警事件与确认、中文指标检索、一小时成本比选和联合验收。[验收范围](logs/2026-12-22-PP-153-portal.md)。

[PP-151 至 PP-152 · #37](https://github.com/lanxinova/smart-power-plant/pull/37) 已合并。燃煤与燃气自动试算和一键部署。[验收范围](logs/2026-12-22-PP-151-portal.md)。

[PP-148 至 PP-150 · #36](https://github.com/lanxinova/smart-power-plant/pull/36) 已合并。驾驶舱、测点字典、连续仿真和按时刻回放。[验收范围](logs/2026-12-22-PP-148-portal.md)。

[PP-147 · #35](https://github.com/lanxinova/smart-power-plant/pull/35) 已合并。统一登录和十二专业只读汇总。[验收范围](logs/2026-12-22-PP-147-portal.md)。

## 2026-12-01 · 第七批：燃气双仓全栈血缘工作台（PP-142 / PP-143）与双条线跨仓契约 CI（PP-144）

- **PP-142 燃机性能血缘验签与试算前端工作台已合并**：[gas-turbine-performance PR #4](https://github.com/lanxinova/gas-turbine-performance/pull/4)（`0057494a682a559e015c4601bfd1d9b28eb9e6b9`），上线 `/lineage-preview` 验签、篡改拦截演练与 ISO 2314 / 联合循环情景试算页，两项 CI 通过。[验收记录](logs/2026-12-01-PP-142-gas-preview-ui.md)
- **PP-143 燃气计量血缘导出前端工作台已合并**：[gas-fuel-metering PR #8](https://github.com/lanxinova/gas-fuel-metering/pull/8)（`75cef1ce8f8127401161e12deba60daa4c1537a8`），上线 `/lineage-export` VALID 读数挑选、双单位与检定快照展示及规范 JSON 一键复制页，两项 CI 通过。[验收记录](logs/2026-12-01-PP-143-gas-export-ui.md)
- **PP-144 燃煤与燃气双条线跨仓契约核验脚手架与 CI 已合并**：[smart-power-plant PR #30](https://github.com/lanxinova/smart-power-plant/pull/30)（`1752bda29cb85c64d5c75a9e9834400f716e88f0`），落地 `verify_cross_plant_contracts.py`、29 项全仓单元测试与 `cross_plant_contracts` 独立 CI 工作流。[验收记录](logs/2026-12-01-PP-144-cross-plant-contracts.md)

## 2026-12-01 · 第六批：预测校准工作台（PP-138）、经营协同与归因工作台（PP-139）及燃气条线跨仓血缘联调（PP-140 / PP-141）

- **PP-138 设备预测校准前端工作台已合并**：[equipment-inspection PR #22](https://github.com/lanxinova/equipment-inspection/pull/22)（`847be67104478cf79e58f12a0dfa98071346f9b5`），补齐未校准启发式口径声明、数据库零泄漏回测、Platt 校准与基线对比表、可靠性曲线及 Playwright `compose-browser` Chromium 验收。[验收记录](logs/2026-12-01-PP-138-predictive-ui.md)
- **PP-139 经营协同与建议归因前端工作台已合并**：[coal-unit-efficiency PR #12](https://github.com/lanxinova/coal-unit-efficiency/pull/12)（`f6f4e7dfe65a8cf235cb0cdc9a75157d8854c87d`），交付 `/dispatch` 分时负电价/检修/爬坡双方案比选页与 `/optimization` 建议归因验证、干扰剔除及失败复盘看板，三项 CI（含 PostgreSQL 16）通过。[验收记录](logs/2026-12-01-PP-139-dispatch-outcome-ui.md)
- **PP-140 / PP-141 燃气条线跨仓热值血缘与燃机情景试算已合并**：[gas-fuel-metering PR #7](https://github.com/lanxinova/gas-fuel-metering/pull/7)（`88b12321bfaaf82d45d5681c23710991e4a3dcdb`）与 [gas-turbine-performance PR #3](https://github.com/lanxinova/gas-turbine-performance/pull/3)（`6012943a2227c49dbb27d2196b3fb93dae4a0bc0`），交付 `gas-metering-lineage/v1` `SHA-256` 摘要契约、标况与双单位核验、零落库 ISO 2314/联合循环试算及 `turbine-output` 接口，真实双应用联调与双仓 CI 全部通过。[验收记录](logs/2026-12-01-PP-140-141-gas-lineage.md)

## 2026-12-01 · 第五批：设备故障预测校准（PP-070）、电价负荷检修燃料协同（PP-080）与燃烧建议效果归因反馈（PP-090）

- **PP-070 设备故障预测口径与概率校准已合并**：[equipment-inspection PR #21](https://github.com/lanxinova/equipment-inspection/pull/21)（`9a1755a85a74b1fb88b6814e18facbb42c97b7fa`），显式区分未校准启发式风险评分与经 Platt 校准的概率评估，新增时间顺序零泄漏数据库回测、先验/启发式基线对比、Brier/BSS/ECE/ROC-AUC 指标与小样本/无增益退化保护，五项 PR CI 与四项 `main` CI 全部通过。[验收记录](logs/2026-12-01-PP-070-risk-calibration.md)
- **PP-080 电价、负荷、检修与燃料成本协同情景决策已合并**：[coal-unit-efficiency PR #10](https://github.com/lanxinova/coal-unit-efficiency/pull/10)（`532bec1a109e66ae4d677ba5678bbef5b04c64b3`），交付可解释多时段情景比选引擎（含负电价、爬坡、检修窗口、启停成本与部分负荷热耗率惩罚），不可行情景显式拦截，三项 CI（含 PostgreSQL 16）通过。[验收记录](logs/2026-12-01-PP-080-economic-dispatch.md)
- **PP-090 燃烧建议执行效果归因与策略反馈闭环已合并**：[coal-unit-efficiency PR #11](https://github.com/lanxinova/coal-unit-efficiency/pull/11)（`e6e4f5fdcbc836a71fd7c44582a4bd06241c4c61`），实现已采纳建议的前后工况快照对比、负荷/煤质漂移干扰剔除（超限归因收益置零）、预测与实测收益严格分列、劣化失败入复盘及灵敏度高估重校准信号，三项 CI（含 PostgreSQL 16）通过。[验收记录](logs/2026-12-01-PP-090-outcome-feedback.md)

## 2026-12-01 · 第四批：跨仓消耗血缘（PP-135）、稳燃与氧量/NOx 六维配煤（PP-136）及制水持久化工作台（PP-137）

- **PP-135 煤场出场到能效试算消耗血缘已合并**：[coal-unit-efficiency PR #9](https://github.com/lanxinova/coal-unit-efficiency/pull/9)（`3a37464610bb5ada15c6755738edfabea5a3051e`），核验煤场 `yard-accounting/v1` 出场单 `SHA-256` 摘要并按多批次 FIFO 吨数自动加权折算入炉情景热值（保留非给煤机直测边界），同步输出机组负荷氧量与稳燃 `Vdaf` 窗口，三项 CI（含 PostgreSQL 16）通过。[验收记录](logs/2026-12-01-PP-135-consumption-lineage.md)
- **PP-136 稳燃挥发分与氧量/NOx 耦合配煤已合并**：[coal-yard-management PR #11](https://github.com/lanxinova/coal-yard-management/pull/11)（`343bb669739f7a6bf68df89de4102e475e6e6ac2`），实现“库存 + 热值硫分 + 标煤单价 + 净烟气 SO₂ + 稳燃 Vdaf + 运行氧量/SCR 出口 NOx”六维配煤比选，跨仓核验化验、采购、能效与环保四端契约，三项 CI（含 PostgreSQL 16）通过。[验收记录](logs/2026-12-01-PP-136-blend-combustion.md)
- **PP-137 制水管理持久化工作台已合并**：[smart-power-plant PR #24](https://github.com/lanxinova/smart-power-plant/pull/24)（`f04ddd9870b901f5fc2ccee9dd4be677766774ae`），在保留离线 CLI 兼容基础上交付双库编号迁移、四角色权限、膜渗透率/回收率异常闭环、趋势看板与容器化 PostgreSQL 16 验收。[验收记录](logs/2026-12-01-PP-137-water-workbench.md)

## 2026-12-01 · 第三批：燃料专业既有仓升级收官（PP-132 采制样链、PP-133 燃料风险核查、PP-134 煤场滚动预测与防二次扣账）

- **PP-132 煤质采制样交接链与检定状态快照已合并**：[coal-quality-monitor PR #9](https://github.com/lanxinova/coal-quality-monitor/pull/9)（`bca3cea5d4a6030b36c6d5b852f36ae7d52e639b`），实现采样→制样→交接单调流转、化验绑定与设备检定状态快照（离线保持 `UNKNOWN`），三项 CI 通过。[验收记录](logs/2026-12-01-PP-132-samples.md)
- **PP-133 燃料作业风险措施核查与幂等转隐患已合并**：[plant-safety PR #8](https://github.com/lanxinova/plant-safety/pull/8)（`08a34543f87a86651e898c315749df59c6ee3e8e`），记录措施适用性与现场核查证据，未落实措施重复确认仅生成一项隐患，复核销号后可从措施直追整改记录，三项 CI（含 PostgreSQL 16）通过。[验收记录](logs/2026-12-01-PP-133-fuel-safety.md)
- **PP-134 煤场滚动库存预测与防二次扣账作业记录已合并**：[coal-yard-management PR #10](https://github.com/lanxinova/coal-yard-management/pull/10)（`0f1f07cf80fa7a318f7e801327376eb568e4b6e1`），支持同煤种多批次千分吨汇总滚动预测（标注假设与缺数、覆盖零消耗与断档预警）及只读引用既有出入库单的现场作业记录，三项 CI（含 PostgreSQL 16）通过。[验收记录](logs/2026-12-01-PP-134-yard-forecast.md)

## 2026-12-01 · 第二批：检定提醒去重（PP-130）、四维配煤净烟气 SO₂ 校核（PP-060）与真实运行实拍（PP-131）

- **PP-130 设备周期维护与检定提醒去重已合并**：[equipment-inspection PR #20](https://github.com/lanxinova/equipment-inspection/pull/20)（`cacc7515e00bf64b2572bee44aa2ce7fb5421866`），新增 `0007_calibration_reminders` 双库迁移与行锁单调阶段去重扫描及续期闭环，候选五项 CI（含 PostgreSQL 16、安全契约与 Compose 浏览器）全部通过。[验收记录](logs/2026-12-01-PP-130-calibration.md)
- **PP-060 四维配煤净烟气 SO₂ 校核已合并**：[coal-yard-management PR #9](https://github.com/lanxinova/coal-yard-management/pull/9)（`d441abbd3723c329c0d15741f70ccfb00ec7f0d4`），按 `6%` 基准氧物料衡算校核 FGD 出口 `SO₂` 浓度并对接环保标准契约，三项 CI（含 PostgreSQL 16）与真实浏览器实测通过。[验收记录](logs/2026-12-01-PP-060-emission.md)
- **PP-131 真实运行实拍与新版演示路线已上线**：[作品站 PR #6](https://github.com/lanxinova/lanxinova.github.io/pull/6)（`e409cf188574a92c351ba8b31314ce2859d5bce5`）及主仓嵌入真实前后端运行截图并升级双模式演示脚本。[记录](logs/2026-12-01-PP-131-screenshots-demo.md)

## 2026-12-01 · PP-060 同口径标煤比价与 PP-129 求职旗舰门面升级

- **PP-060 同口径燃料成本比较已合并**：[coal-yard-management PR #8](https://github.com/lanxinova/coal-yard-management/pull/8)（`117f862b68d85ecae97fc2040f93f25d3edc679a`），在单次库存快照下支持统一税费/交货口径声明与燃料采购未取消订单单价核验，以精确 `Decimal` 交叉乘积比选 `7000 kcal/kg` 标准煤单价（元/tce）与 GJ 成本，并提供前端试算页。本地 64 项、前端构建及候选/master 三项 CI（含 PostgreSQL 16）全部通过。[验收记录](logs/2026-12-01-PP-060-cost.md)
- **PP-129 求职展示与核心源码通关升级**：[个人作品站 PR #5](https://github.com/lanxinova/lanxinova.github.io/pull/5)（`693d188d35ea99da87f97ac27e182c461ab6c474`）上线 12 模块全景与浏览器端“交互式工程故障与口径演练台”；主仓重构旗舰版 [README.md](../README.md) 并新增 [4 段核心源码逐行拆解与高压追问通关手册](docs/INTERVIEW-CODE-WALKTHROUGH-20261201.md)。[记录](logs/2026-12-01-PP-129-portfolio-makeover.md)

制水管理离线分析首版已交付，覆盖虚构拓扑、班次状态、水量平衡、同工况相对渗透率与单位产水直接成本。后续按需评审数据库、权限和网页。[PP-126 验收记录](logs/2026-11-30-PP-126-water.md)

化学专项 PP-122 至 PP-125 已合并。[固定提交、验证与边界](logs/2026-11-30-PP-122-chemistry.md)。制水管理保留在路线图；askdoc 暂停迭代。

## PP-121 条款追溯 · 2026-11-30

PP-121 已交付本地版本化条款与点检任务快照。两版虚构条款在两份完成任务中保持各自的版本、页码和文字。下一单元从设备周期维护与检定到期提醒开始。[验证与边界](logs/2026-11-30-PP-121-clauses.md)

## PP-060 化验来源 · 2026-11-30

配煤比较可按人工声明的入场批次关联读取入厂化验，校验批次、化验 ID、单位和基准，以同记录水分折算收到基硫分。下一单元比较同口径燃料成本。[验收记录](logs/2026-11-30-PP-060-lab.md)

## 2026-11-30 · PP-060 配煤比较

同机组等吨数配煤比较已合并至煤场 master。两方案共用一次库存读取，校验库存、加权热值和硫分。下一单元关联化验来源与基准，随后扩展成本比较。[验收记录](logs/2026-11-30-PP-060-blend.md)

## 2026-11-29 · PP-059 已交付

煤场 [PR #5](https://github.com/lanxinova/coal-yard-management/pull/5) 已合并至 master（2c130d7）。盘点提交后库存变动会使旧单失效；按千分吨分摊并保护并发出入库。本地 58 项通过，候选及 master 的后端、前端、PostgreSQL 检查均通过。 下一步为 PP-060，在同一库存和煤质输入下比较两个配煤情景。[本轮记录](logs/2026-11-29-PP-059-stocktake.md)

更新：2026-10-29 UTC。详细依据：[首次基线核对](evidence/2026-10-09-baseline.md)。

## 目标与定位

用户希望专门记录电厂数智化进程，并让后续智能协作开工先读、收尾回写，减少重复工作与进度遗忘。`smart-power-plant/progress/` 是统一接续入口；同仓库原有作品集导览和历史证据保留。创建新仓库的连接权限不足，因此使用可写的现有文档仓库。

已有 10 个业务代码仓库和 1 个总览仓库，覆盖燃料采购、运输、煤质、煤场、设备、安全、排放、燃煤能效、燃气计量及燃机性能。现状可概括为：业务数字化已有骨架，流程协同已有局部闭环，智能辅助正在形成。尚不能认定全厂统一优化或持续决策闭环已完成。

项目仍是个人软件原型与模拟场景。当前未证明全平台联合验收、现场 DCS/SIS 接入或实测经济收益；数智化路线暂不按现场实现难度排序。

## 已交付，默认不重做

| 范围 | 已交付内容 | 固定代码基线 |
|---|---|---|
| equipment-inspection | 采购余量与联动原因可见；保留采购Decimal/容量/编号/超收和不可变安全消息/严格ACK/恢复；保留库存重放/盘点/流程/迁移保护 | `09ee584457a3af50192a64d84930c0805bc9bfad`；PR #16，包含前序集成 |
| coal-quality-monitor | 煤质来源导出与双应用契约；保留热值单位/基准/范围、非有限输入、运输和评分保护 | `6de486294c5040117de51e8f46b54960b4688d0b`；PR #7，包含前序保护 |
| plant-safety | 原子联动收据/内容冲突/身份回执、三入口共用编号；保留检查归属与14/30天期限/历史/竞争保护 | `6f12503f00fdd485a55e737f17d08e8ff8b833f0`；PR #4，包含 PR #2/3 |
| coal-unit-efficiency | 完整煤质测量和时区依据持久保存、UUID幂等冲突、按测量/情景关联ID预览；保留原算法与保护 | `a214bfddd79236f4bd9930899344c7b08e0b0db2`；PR #7 |

本批2026-10-12至14实际验证设备完整608、前端18及构建；安全完整119/1刻意跳过（PG外键阻止的人工损坏映射，SQLite覆盖）；接续25项，固定候选与业务main CI通过，[整批证据](evidence/2026-10-14-procurement-safety.md)。煤质201/6与能效依据已有固定历史证据，本批未复跑，不据此推断全厂验收。两个真实应用提交后丢ACK、发送进程重启/源数据变更仍重放原消息已验证；不声称跨库exactly-once。

## 本轮新增交付

2026-10-28：安全PR5/a972bd8升级操作说明；设备PR16/09ee584采购余量与联动原因；能效PR3/974d526带来源血缘的煤质热值情景适配。完整本地设备366通过248环境跳过、前端18/构建/audit0、浏览器5；能效146通过；候选CI全部成功，主分支验收通过。详见[本轮证据](evidence/2026-10-28-visibility-coal-preview.md)。不把说明文档当已演练恢复，不把情景关联当真实入炉或持久映射。

## 2026-10-28 后续交付

PP053能效PR5/30e8e6a加强日期边界测试；PP054煤质PR5/1973c4a可从入厂化验导出带来源身份与操作者声明时区的能效measurement。完整煤质213通过，合成记录实际经过两个API，4000 kcal/kg得到16747.2 kJ/kg；候选和默认分支CI均通过。时间依据需调用者保存，系统不识别模拟与现场数据，跨系统持续回归PP055待做。

## 2026-10-29 新增交付

PP055煤质PR6/308b3ba：CI固定能效版本，使用两个隔离进程运行真实导出与预览契约；候选/main三项CI成功。PP056能效PR6/81233d8：保存操作者声明的批次—机组情景关联，UUID幂等、按来源批次分页查回、明确选择后预览；SQLite完整167项、独立PostgreSQL10项（含并发/分页）、候选和master三项CI通过。关联不是实际入炉证明；时间声明依据尚由调用者保存，PP057继续。详情见[批次日志](logs/2026-10-29-PP-055-056.md)。

## 面试学习入口

用户希望从基础学习如何回答面试问题。先读[问答手册](docs/INTERVIEW-ANSWER-GUIDE.md)：用通俗例子解释项目、12个常见问题、术语与一周练习；个人贡献按真实情况填写，不把AI生成内容视为用户已掌握。用户主动学习问题优先；技术后续以CURRENT和SESSION为准。

## 当前重点

- 2026-10-14 用户明确本轮以未来求职、面试讲解为目标：PP-100 已通过[PR #14](https://github.com/nizuowanzhenbang/smart-power-plant/pull/14)合并[讲解卡](docs/INTERVIEW-CARDS-20261014.md)与[前沿主方案/国产备用设计](docs/INTERVIEW-TECH-ROADMAP-20261014.md)。RAG、时序基础模型、联合优化和国产环境均为待实施设计；不增加已交付软件能力或现场收益。原业务候选保留，详见 CURRENT/SESSION。
- PP-001 进度入口与 PP-010 整改期限已合并，完整状态见 CURRENT.md。
- PP-002 已归档 [接续审查](docs/CONTINUITY-REVIEW-20261011.md)，其缺口是当时快照；本轮 PP-003/004/005 已合并，25 项回归、实际 GitHub 保存/切换和 CI 通过；独立冷恢复已演练。见 CURRENT 和接续发布证据。
- PP-020 已合并；B-20261012-01 的 PP-030/040/041均已合并，三任务分别签收，无活动认领；旧3个审查Minor已由PP031/042/043交付；日期极值PP052已修复；测试断言精度PP053已完成，实际阶段以CURRENT/SESSION为准。不重做已有保护。
- 长期数智化线依次关注：统一业务身份与口径、可靠跨系统链路、煤质到配煤/燃烧/排放联合决策、预测校准与执行效果反馈。
- 按 D-006 自主推进一批多个可独立验收单元，以 CURRENT/TASKS 为准；远期路线图不自动变成本轮全部范围。

## 尚未完成的关键能力

全厂统一数据语义、经校准的设备故障预测、有约束的联合寻优、电价/负荷/检修/燃料经营协同，以及“建议—执行—效果验证—策略修正”的反馈链。设备风险加权排序不能直接视为故障概率；燃烧推荐氧量仍由负荷经验公式确定，回归主要用于估算收益。

## 接续入口

按同一中央 SHA 先读 AGENTS/SUMMARY/[CURRENT](CURRENT.md)/[TASKS](TASKS.md) 和 [SESSION](SESSION.json)，再核对目标代码仓库实际 HEAD。集成指令状态见 [REPOSITORIES.md](REPOSITORIES.md)；读取或回写失败必须显式记录。

## PP057 本轮升级

能效PR7/a214bfd已合并，完整SQLite185通过、候选PostgreSQL28通过，候选与master三项CI全部成功。时间依据与完整测量按不可变记录保存，可明确引用记录及情景关联ID预览。内容SHA256仅标记接收版本，不认证上游真实性。煤质PR7/6de4862扩展真实双进程契约，候选与main三项CI均成功，状态见[本轮日志](logs/2026-10-29-PP-057-time-evidence.md)。下一步PP050核查实际批次消耗来源，不把情景关联当入炉事实；面试手册同步增加通俗案例。

## 本轮煤场升级

PP050来源核查见[固定源码记录](docs/PP050-CONSUMPTION-DISCOVERY-20261029.md)。PP058煤场PR2/ccc6f7e提供经过校验的账面FIFO出场依据；SQLite25、候选及master三项CI均通过，历史物理来源未被验证。PP059开展中：煤场PR3/551a0b8保护数量与单次FIFO扣减，SQLite53及候选/master三项CI通过；盘点调差与并发安全尚待加固，具体以[本轮日志](logs/2026-10-29-PP-058-059-yard.md)和SESSION为准。

## 个人网站展示

[个人网站](https://nizuowanzhenbang.github.io/#projects)已展示数智化电厂项目及[介绍文章](https://nizuowanzhenbang.github.io/article.html?slug=smart-power-plant)；网站PR1/c88aefb合并，Pages部署成功。见[PP102日志](logs/2026-11-03-PP-102-personal-site.md)。模板中的其他项目与文章已标为示例；PP059盘点及并发仍待续。

2026-11-03 用户反馈首页难以看到项目；PP103网站PR2/15d1903将数智化电厂提升到首屏，并核验线上内容；见[记录](logs/2026-11-03-PP-103-home-visibility.md)。

2026-11-03 PP104已发布[数智化电厂技术作品页](https://nizuowanzhenbang.github.io/power-plant.html)，涵盖10个仓库、架构、技术案例与证据；网站PR3/10587a2，Pages及浏览器验证通过。以项目原型和实际验证范围为准，不虚构个人贡献。

2026-11-03 PP105依据用户反馈在[技术作品页](https://nizuowanzhenbang.github.io/power-plant.html)的每个案例增加对应GitHub仓库和源码按钮；网站PR4/19c8ece，Pages及三种屏幕检查通过。

燃料专业五仓既有升级（`PP-121`、`PP-130`、`PP-132`、`PP-133`、`PP-134`）已全部合并且通过默认分支 CI；三个拟建仓库规划保留在 [PP-120 设计评审稿](plans/PP-120-fuel.md)。
