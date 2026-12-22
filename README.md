# 数智化电厂 · 12 模块工业软件工程作品集（Smart Power Plant）

[运行中心 · 统一登录与十二专业工作台](portal/README.md) · 本机部署、权限和验收说明

> **将电厂一线运行痛点转化为可验证的后端一致性、数据血缘与辅助决策软件工程实践。**  
> 在线交互作品集（含浏览器端故障演练台）：**[https://lanxinova.github.io/power-plant.html](https://lanxinova.github.io/power-plant.html)** ｜ 国内镜像总览：**[Gitee 仓库](https://gitee.com/lanxinova/smart-power-plant)**

![Python](https://img.shields.io/badge/Python-3.11%2B%20%7C%20FastAPI-0f766e)
![Database](https://img.shields.io/badge/Database-PostgreSQL%2016%20%7C%20SQLite-1d4ed8)
![Frontend](https://img.shields.io/badge/Frontend-React%2018%20%7C%20TypeScript-0369a1)
![Verification](https://img.shields.io/badge/CI-GitHub%20Actions%20%2B%20Contract%20Tests-15803d)

---

## 一、项目定位与核心工程价值

发电厂生产管理横跨 **买煤 → 运煤 → 化验 → 堆存配煤 → 设备点检 → 安全隐患 → 化学制水 → 燃烧能效与环保排放**。传统信息化系统的常见问题并非“缺少录入页面”，而是**弱网重试产生重复工单、并发出入库被旧盘点单覆盖、收到基与干基或原煤吨价与标煤单价混算、规程升版污染历史台账**。

本作品集由 **1 个总览与证据主仓 + 10 个独立业务仓库 + 2 个主仓内子项目（化学监督、制水管理）** 组成，重点展示：

1. **跨服务最终一致性**：事务性 Outbox + 接收端唯一来源收据 + SHA-256 载荷指纹 + 严格身份回执，经双独立进程丢弃首次 ACK 与重启故障注入验证。
2. **高并发账实守恒**：`BeforeValidator + Decimal` 拦截非有限数与精度越界；煤场盘点采用 `StocktakeBaseline` 失效哨兵（HTTP 409）与千分吨整数 **最大余额法（Largest Remainder Method）** 零尾差分摊。
3. **工业数据口径与四维配煤算账契约**：打通燃料采购订单单价、入厂化验（干基硫折算收到基硫）、环保监测 `6%` 基准氧排放标准与煤场单次库存快照，以精确 `Decimal` 同步比选 **7000 kcal/kg 标准煤单价（元/tce）** 与 **脱硫（FGD）出口净烟气 SO₂ 折算浓度（mg/Nm³）**。
4. **版本冻结、检定去重与克制的智能辅助**：化学监督按采样 UTC 日期冻结生效标准版本；设备点检冻结规程条款快照，并以行锁实现周期维护/计量检定临期与超期提醒幂等去重；燃煤能效按时间顺序 80/20 留出评估，未达基线自动降级为确定性规则。

> **工程诚实边界**：本项目为面向电力信息化、数智化、后端架构与数据治理岗位的**个人软件原型**，全部使用虚构规程与模拟数据。未接入现场生产控制网（DCS/SIS），不替代“两票三制”与正式安全规程，亦不将模拟算例宣称为实测节煤收益。

---

## 二、全厂模块协同与跨库契约架构

```mermaid
flowchart TB
  subgraph FUEL["燃料供应链与配煤算账闭环"]
    FP["fuel-procurement<br/>供应商 · 合同 · 采购订单单价"]
    CT["coal-transport-monitor<br/>运煤重量 / 时长 / 铅封风控"]
    CQ["coal-quality-monitor<br/>港口vs入厂化验 · 单位与基准强契约"]
    CY["coal-yard-management<br/>严格FIFO · 并发盘点409 · 7000大卡标煤比价"]
    CT -->|运输异常证据| CQ
    FP <-->|订单履约核对 & 入场回执 / 单价核验| CY
    CQ -->|入厂化验 St,d→St,ar 折算| CY
  end

  subgraph OPS["设备点检、安全与化学监督闭环"]
    AD["askdoc（历史参考）<br/>版本化规程条款快照格式"]
    EI["equipment-inspection<br/>点检路线 · 条款快照冻结 · 备件采购"]
    PS["plant-safety<br/>原子联动收据 · 三入口隐患状态机 · 危化品"]
    CS["chemistry-supervision（主仓子项目）<br/>采样UTC日期规则冻结 · revision乐观锁审计"]
    WT["water-treatment-management（主仓子项目）<br/>制水拓扑水量平衡 · 同工况膜渗透率与吨水成本"]
    AD -.->|生成任务时冻结条款引用| EI
    EI ==>|Transactional Outbox + 严格ACK| PS
  end

  subgraph ENERGY["机组能效、燃机与环保监测"]
    CE["coal-unit-efficiency<br/>反平衡耗差 · 时区血缘快照 · 80/20留出降级"]
    EM["emission-monitoring<br/>烟气在线告警 · 脱硫与废水独立化验台账"]
    GM["gas-fuel-metering<br/>标况温压补偿 · GC在线热值 · 三方日对账"]
    GT["gas-turbine-performance<br/>ISO工况修正 · 性能基线退化监测 · 燃料缓存"]
    CQ ==>|导出测量 + 操作者时区声明依据| CE
    EM -.->|6%基准氧超低排放SO2标准核验| CY
    GM -->|热值与气量数据 / 本地缓存回退| GT
  end
```

### 系统真实运行界面实拍（基于模拟数据集）

| 煤场库存与自燃/库龄监控总览（React + AntD 5 + ECharts） | 同快照四维配煤试算（库存 · 热值 · 标煤单价 · 净烟气 SO₂） |
|---|---|
| ![煤场库存总览实拍](docs/screenshots/yard-dashboard.png) | ![四维配煤比价与SO2校核实拍](docs/screenshots/blend-compare-4d.png) |
| 汇总启用堆区、总库存、`>30天` 红牌库龄批次、`24h` 高温测点与待审盘点单 | 方案 A 净烟气 `SO₂ = 36.35 mg/Nm³` 超 `35` 限值自动拦截；方案 B 压降至 `34.68 mg/Nm³` 达标且标煤单价更优（`¥773.26/tce`） |

---

## 三、四大硬核源码案例（可直接点击核验）

| 核心工程问题 | 解决方案与关键技术细节 | 固定源码与自动化验证证据 |
|---|---|---|
| **01 弱网丢回执下跨服务如何不漏单、不重单？** | 设备端缺陷与不可变 `SafetyOutbox` 同事务提交；安全端 `IntegrationReceipt` 校验规范化 JSON 的 SHA-256 指纹，配 8 次 `IntegrityError` 回滚重试环与三入口统一日序号表：重传幂等返回，篡改内容报 `409`。 | [Outbox 源码](https://github.com/lanxinova/equipment-inspection/blob/2312540c6d4c85ac0b921100937476067f87a506/backend/app/models/safety_outbox.py) · [原子收据源码](https://github.com/lanxinova/plant-safety/blob/6f12503f00fdd485a55e737f17d08e8ff8b833f0/backend/app/api/integration.py) · [双进程恢复证据](progress/evidence/2026-10-14-procurement-safety.md) |
| **02 盘点期间并发拉煤出场如何防覆盖与尾差？** | 建盘点单写入 `StocktakeBaseline` 哨兵，任何出入库（含先入后出同总数）立即使旧盘点失效并报 `409`；审批按整数千克（`0.001t`）执行 `divmod` 最大余额法分摊，总和零尾差且不破坏 FIFO。 | [盘点并发源码](https://github.com/lanxinova/coal-yard-management/blob/d441abbd3723c329c0d15741f70ccfb00ec7f0d4/backend/app/api/stocktake.py) · [PostgreSQL 并发测试](https://github.com/lanxinova/coal-yard-management/blob/d441abbd3723c329c0d15741f70ccfb00ec7f0d4/backend/tests/test_yard_quantity.py) · [PR #5 记录](progress/logs/2026-11-29-PP-059-stocktake.md) |
| **03 配煤算账如何兼顾“标煤成本”与“超低排放红线”？** | 单次 SQL 快照读取两方案批次；校验入厂化验折算收到基硫分，核验采购订单单价与环保系统 `6%` 基准氧标准（拒绝 `15%` 燃机基准氧）；以 `Decimal` 比选 `7000 kcal/kg` 标煤单价与净烟气 `SO₂` 浓度。 | [标煤比价源码](https://github.com/lanxinova/coal-yard-management/blob/d441abbd3723c329c0d15741f70ccfb00ec7f0d4/backend/app/services/blend_cost.py) · [SO₂ 校核源码](https://github.com/lanxinova/coal-yard-management/blob/d441abbd3723c329c0d15741f70ccfb00ec7f0d4/backend/app/services/blend_emission.py) · [PR #9 记录](progress/logs/2026-12-01-PP-060-emission.md) |
| **04 标准升版、定时重跑与模型漂移如何防串版与扰民？** | 化学监督按采样 UTC 日期锁定当时生效标准版本，`revision` 乐观锁与审计同事务；设备点检冻结规程条款快照并以行锁对检定临期/到期提醒幂等去重；能效模型按前 80% / 后 20% 留出对比基线自动降级。 | [化学监督源码](projects/chemistry-supervision/backend/main.py) · [检定去重源码](https://github.com/lanxinova/equipment-inspection/blob/cacc7515e00bf64b2572bee44aa2ce7fb5421866/backend/app/services/calibration.py) · [PP-130 记录](progress/logs/2026-12-01-PP-130-calibration.md) |

---

## 四、12 个业务模块仓库与入口矩阵

| 领域 | 模块名称 | 仓库 / 目录入口 | 默认分支 | 核心业务闭环 |
|---|---|---|---|---|
| **燃料与煤场** | 燃料采购管理 | [lanxinova/fuel-procurement](https://github.com/lanxinova/fuel-procurement) | `main` | 供应商准入评分、合同分级审批、采购订单履约与煤场入库回执 |
| | 煤炭运输监控 | [lanxinova/coal-transport-monitor](https://github.com/lanxinova/coal-transport-monitor) | `main` | 运煤车到发重量亏吨（>3‰）、超时与铅封异常筛查告警 |
| | 煤质化验监督 | [lanxinova/coal-quality-monitor](https://github.com/lanxinova/coal-quality-monitor) | `main` | 港口 vs 入厂六维化验比对、热值单位与分析基准强校验、测量血缘导出 |
| | 煤场库存与配煤 | [lanxinova/coal-yard-management](https://github.com/lanxinova/coal-yard-management) | `master` | 严格 FIFO 出场、三档温度防自燃、并发盘点保护、同快照配煤与标煤单价试算 |
| **设备与安全** | 设备点检与备件 | [lanxinova/equipment-inspection](https://github.com/lanxinova/equipment-inspection) | `main` | 路线与化学定期触发、规程条款快照、离线重传幂等、缺陷闭环与安全 Outbox |
| | 安全与危化品 | [lanxinova/plant-safety](https://github.com/lanxinova/plant-safety) | `main` | 危化品版本冲突保护、安全检查归属隔离、三入口隐患状态机与整改期限 |
| **化学与环保** | 化学监督工作台 | [projects/chemistry-supervision](projects/chemistry-supervision/README.md) | 主仓 `main` | 水/汽/油版本化规则发布、按采样 UTC 日期冻结判定、仪表比对与异常审批审计 |
| | 制水管理分析 | [projects/water-treatment-management](projects/water-treatment-management/README.md) | 主仓 `main` | 制水线班次水量平衡、累计体积回收率、吨水直接成本与同工况膜相对渗透率 |
| | 烟气排放与废水 | [lanxinova/emission-monitoring](https://github.com/lanxinova/emission-monitoring) | `master` | SO₂/NOx/烟尘监测超标闭环、合规月报及脱硫/废水离线化验唯一身份台账 |
| **能效与燃机** | 燃煤机组能效 | [lanxinova/coal-unit-efficiency](https://github.com/lanxinova/coal-unit-efficiency) | `master` | 反平衡锅炉效率与供电煤耗耗差、煤质时区血缘预览、时间留出评估与降级 |
| | 燃气燃料计量 | [lanxinova/gas-fuel-metering](https://github.com/lanxinova/gas-fuel-metering) | `main` | 管道气标况温压补偿、GC 在线组分热值、计量质量判定与三方日对账 |
| | 燃机性能监测 | [lanxinova/gas-turbine-performance](https://github.com/lanxinova/gas-turbine-performance) | `main` | 燃机与联合循环 ISO 工况修正、出厂性能基线偏差识别与上游燃气缓存回退 |

*(注：本地规程条款提取工具 [lanxinova/askdoc](https://github.com/lanxinova/askdoc) 已暂停功能迭代，固定版本仅作点检条款引用结构参考，详见 [askdoc 说明](docs/ai-handoff/askdoc.md)。)*

---

## 五、求职面试导览与快速核验

### 1. 面试讲解与现场演示材料
- **[在线交互式故障演练台（推荐面试共享屏幕使用）](https://lanxinova.github.io/power-plant.html#sandbox)**：零环境依赖，点按演示 Outbox 丢回执重传、盘点并发 409、配煤标煤单价算账与采样日期规则冻结。
- **[核心源码逐行拆解与高频压力追问通关手册](progress/docs/INTERVIEW-CODE-WALKTHROUGH-20261201.md)**：针对 4 段必考核心事务/算法代码的逐行导读，以及工程边界、协作方式标准应答。
- **[求职讲解卡与岗位定制话术](progress/docs/INTERVIEW-CARDS-20261014.md)** ｜ **[从零开始的通俗面试问答练习册](progress/docs/INTERVIEW-ANSWER-GUIDE.md)**
- **[10 分钟本地演示路线](docs/DEMO.md)** ｜ **[前沿智能辅助与国产化备用架构设计](progress/docs/INTERVIEW-TECH-ROADMAP-20261014.md)**（待实施设计稿）

### 2. 本仓自检与跨仓证据核验命令
主仓内置纯 Python 标准库编写的结构与远端发布核验工具 `progress_tools`，对文档本地链接、会话状态及 [RELEASES.json](progress/RELEASES.json) 登记的固定提交和 GitHub Actions 检查结果执行强校验：

```bash
# 运行主仓 25 项进度工具回归测试
python -m unittest discover -s tests -v

# 运行制水管理子项目离线分析回归与样例复算
cd projects/water-treatment-management && python -m unittest -v && python analysis.py demo.json && cd ../..

# 核对中央台账结构与本地链接完整性（离线）及 GitHub 真实合并/CI 状态（在线）
python -m progress_tools check --offline
python -m progress_tools --repo lanxinova/smart-power-plant check --remote
```

---

## 六、研发治理、版本化工作记忆与历史档案

为防止多模块长期迭代中的重复建设、口径漂移与证据遗失，本项目在 [progress/](progress/README.md) 维护版本化工程台账：

- **进度与规划**：[全局摘要 SUMMARY.md](progress/SUMMARY.md) · [当前交接 CURRENT.md](progress/CURRENT.md) · [任务队列 TASKS.md](progress/TASKS.md) · [仓库基线 REPOSITORIES.md](progress/REPOSITORIES.md) · [能力演进路线 ROADMAP.md](progress/ROADMAP.md) · [架构决策记录 DECISIONS.md](progress/DECISIONS.md)
- **源码导入与模块交接**：跨环境检出指南见 [AI-IMPORT.md](AI-IMPORT.md)，12 个模块各自的链路入口与回归命令见 [AI-HANDOFF.md](AI-HANDOFF.md)，协作与回写规范见 [AGENTS.md](AGENTS.md) 及 [progress/AGENTS.md](progress/AGENTS.md)。
- **早期阶段归档证据**：[煤质非有限数保护](docs/RELEASE-COAL-FINITE-20261005.md) · [安全检查归属隔离](docs/RELEASE-SAFETY-20261004.md) · [煤质重评保护](docs/RELEASE-COAL-QUALITY-20261004.md) · [设备库存与收货基线](docs/RELEASE-STOCKTAKE-20261004.md) · [早期总体方案归档](docs/ARCHITECTURE-HISTORY.md)
