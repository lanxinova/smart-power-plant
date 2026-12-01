# 面试通关实战：4 段核心源码逐行拆解与高压追问手册

更新日期：2026-12-01。本手册直接锚定各仓库**已合并真实源码**（精确到文件名、数据表、函数与异常处理分支），帮助你在技术面、业务面与主管面中不仅“讲得出架构”，更能**当场打开代码讲清每一行防御逻辑**。

> **黄金原则**：结合你真实的**计算机科班背景 + 电厂一线运行经历**优势作答；只把你真正看懂并能复述的部分讲成“我掌握的实现”，模拟数据与未上线边界大方坦诚说明——在电力信息化与后端工程面试中，**懂现场规程 + 代码扎实 + 边界诚实**就是最高排面。

---

## 一、开场 60 秒“立住人设”模板（三选一）

### 模板 A：投递发电集团数科 / 电厂信息化 / 生产技术数字化岗（最推荐）
> “您好，我是计算机专业毕业，同时有电厂一线运行相关经历。在现场我深感很多生产痛点不是缺页面，而是**弱网补传建重单、盘点期间拉煤导致账实打架、干基硫和原煤吨价直接混算、以及规程升版污染历史台账**。
> 所以我围绕燃料、煤场、点检、安全、化学和能效构建了一套 12 模块的软件原型，用 FastAPI、PostgreSQL 和 React 重点攻克了四件事：**事务性 Outbox 跨系统可靠投递、千分吨最大余额法并发盘点保护、打通采购与化验的 7000 大卡标煤比价、以及采样 UTC 日期标准冻结**。所有核心链路都配了真实 PostgreSQL 并发和双进程故障回归。今天我可以结合在线演练台或具体源码向您汇报。”

### 模板 B：投递通用 Python 后端 / 系统研发岗
> “您好，我主攻 Python / FastAPI + PostgreSQL 后端开发，兼具能源工业现场背景。我独立维护了一套多服务解耦的工业业务原型，重点解决分布式与高并发下的数据一致性问题：包括基于 **Transactional Outbox + 接收端原子收据与 SHA-256 指纹** 的跨库幂等投递、**乐观锁/行锁结合快照哨兵表**防并发覆盖、以及全链路 **Decimal 精确金额与交叉乘积比选**。关键故障路径均通过 GitHub Actions 下的 PostgreSQL 16 服务容器和双独立进程契约测试验证。”

### 模板 C：投递网络安全 / 数据安全与治理岗
> “您好，我具备计算机背景与电厂运行经历，重点关注工业业务系统中的**身份权限隔离、输入边界安全、防篡改审计与数据血缘可信**。在我的数智化电厂原型中，针对越权审批、伪造关联单号、非有限浮点数（`NaN/Infinity`）注入、重放篡改及并发竞争，落地了角色依赖守卫、跨服务共享密钥鉴权、SHA-256 载荷指纹核对、`revision` 乐观锁同事务审计以及不可变来源血缘记录。”

---

## 二、4 段必背核心源码（面试官深挖代码时直接亮这四张牌）

### 王牌 1：跨系统可靠联动（Outbox + 原子收据 + 8 次竞争回滚环）
- **固定源码**：
  - 发送端：[equipment-inspection · `backend/app/models/safety_outbox.py`](https://github.com/lanxinova/equipment-inspection/blob/2312540c6d4c85ac0b921100937476067f87a506/backend/app/models/safety_outbox.py)
  - 接收端：[plant-safety · `backend/app/api/integration.py`](https://github.com/lanxinova/plant-safety/blob/6f12503f00fdd485a55e737f17d08e8ff8b833f0/backend/app/api/integration.py)
- **你必须讲清的 4 个代码细节**：
  1. **为什么发送端 `SafetyOutbox` 用 `defect_id` 做非自增主键？**  
     一个重大缺陷最多对应一条不可变待发快照，与缺陷主记录在**同一个本地数据库事务**提交——彻底消灭“本地提交成功、进程崩溃漏发 HTTP”的窗口。
  2. **接收端怎么算指纹防篡改？**  
     `normalized_payload()` 先把时间统一转 UTC（`normalize_utc`）、空串归一，再用 `sha256(json.dumps(original, sort_keys=True, separators=(',', ':')).encode()).hexdigest()` 生成确定性摘要写入 `IntegrationReceipt`。
  3. **接收端 `receive_hazard` 为什么要写 `for _ in range(8):` 循环捕获 `IntegrityError`？**  
     当两个并发重试请求同时穿过首次查询，或者与人工新建隐患争抢同一天的隐患日序号（`allocate_hazard_number`）触发唯一键冲突时，`db.rollback()` 整事务回滚并在下一轮循环立即命中 `_existing_receipt`：指纹相同返回 `200` 原单号（幂等），指纹不同返回 `409 Conflict`（防静默覆盖篡改）。
  4. **怎么验证的？**  
     不是单元测试 mock 了事，而是拉起两个真实进程和两个独立数据库，中间代理故意丢掉第一次 HTTP 回执，重启发送进程并篡改源表字段后再重传，证明发出的仍是原冻结快照且安全库只有 1 张隐患单。

---

### 王牌 2：煤场并发盘点失效哨兵与“最大余额法”零尾差调账
- **固定源码**：[coal-yard-management · `backend/app/api/stocktake.py`](https://github.com/lanxinova/coal-yard-management/blob/117f862b68d85ecae97fc2040f93f25d3edc679a/backend/app/api/stocktake.py)
- **你必须讲清的 3 个代码细节**：
  1. **为什么光比对 `total == book_inventory` 还不够，必须建 `StocktakeBaseline` 表？**  
     假设提交盘点时账面是 `100t`；等待主管审批期间，现场先入场 `+10t` 新煤、又按 FIFO 出场 `-10t` 老煤，账面总数**恰好还是 `100t`**，但底层批次结构已经全变了！因此 `create_stocktake` 写入 `StocktakeBaseline` 哨兵行，任何入库、出库或盘点生效都会调用 `invalidate_baselines(db, yard_id)` 删掉哨兵；审批时只要 `db.get(StocktakeBaseline, s.id) is None`，直接返回 `HTTP 409` 要求重盘。
  2. **按比例缩放多批次库存时，怎么保证调完后各批次之和 100% 等于实测库存、不差 0.001 吨？**  
     普通 `round(weight * target / total, 3)` 会产生四舍五入累计尾差。源码先把吨转换成整数千克（`* 1000`），用 `divmod(target * weight, total)` 取整商和余数，再按**最大余额法（Largest Remainder Method）**把剩余千克数优先分给余数最大的批次（余数相同按 `StockIn.id` 稳定排序）：
     ```python
     shares = [divmod(target * weight, total) for weight in weights]
     quantities = [whole for whole, remainder in shares]
     residual = target - sum(quantities)
     for index in sorted(range(len(shares)), key=lambda i: -shares[i][1])[:residual]:
         quantities[index] += 1
     ```
     数学上严格保证 `sum(quantities) == target`，一公斤都不会多、一公斤都不会少！
  3. **输入层怎么防 `NaN` 把 JSON 错误响应本身搞崩？**  
     在 `schemas/quantity.py` 的 `BeforeValidator` 中先拦截 `bool`（Python 里 `isinstance(True, int)` 为真！）并将非有限浮点数转为字符串交后续字段校验拒绝，确保 `422` 响应永远合法可序列化。

---

### 王牌 3：四系统联动配煤、7000 大卡标煤单价与净烟气 SO₂ 校核（PP-060）
- **固定源码**：
  - [coal-yard-management · `backend/app/api/blend.py`](https://github.com/lanxinova/coal-yard-management/blob/d441abbd3723c329c0d15741f70ccfb00ec7f0d4/backend/app/api/blend.py)
  - [coal-yard-management · `backend/app/services/blend_lab.py`](https://github.com/lanxinova/coal-yard-management/blob/d441abbd3723c329c0d15741f70ccfb00ec7f0d4/backend/app/services/blend_lab.py)
  - [coal-yard-management · `backend/app/services/blend_cost.py`](https://github.com/lanxinova/coal-yard-management/blob/d441abbd3723c329c0d15741f70ccfb00ec7f0d4/backend/app/services/blend_cost.py)
  - [coal-yard-management · `backend/app/services/blend_emission.py`](https://github.com/lanxinova/coal-yard-management/blob/d441abbd3723c329c0d15741f70ccfb00ec7f0d4/backend/app/services/blend_emission.py)
- **你必须讲清的 4 个代码细节**：
  1. **业务洞察（一开口就让电厂领导点头）**：  
     `4000 kcal/kg` 的煤卖 `520 元/t`，`5500 kcal/kg` 的煤卖 `660 元/t`——只看原煤吨价前者便宜 `140 元/t`，但折算成 `7000 kcal/kg` 标准煤后，前者是 `520 × 7000 / 4000 = 910 元/tce`，后者仅 `840 元/tce`！而且化验室测的硫分常是干基 `St,d`，必须结合同一张化验单的全水分折算收到基 `St,ar = St,d × (100 - Mt,ar) / 100`。
  2. **跨服务防伪核验**：  
     `/api/blends/compare-cost` 先核对煤场批次自身的 `StockIn.order_no == link.order_no`（防张冠李戴拿低价合同套高价煤堆），再按订单号去重请求燃料采购服务，拦截 `CANCELLED` 订单；同时要求调用人显式声明统一税费（含税/不含税）与交货口径（到厂/发运港）。
  3. **6% 基准氧净烟气 SO₂ 超低排放边界**：  
     煤场粗放硫上限（如 `1.2%`）合格，不等于脱硫出口能守住 `35 mg/Nm³` 超低排放红线。`blend_emission.py` 按 `6.0%` 基准氧干烟气量、硫转化率与 FGD 脱硫效率精确衡算入口与出口 `SO₂` 浓度；关联环保监测服务现行标准时，若误配燃机 `15%` 基准氧标准立即返回 `409` 拦截。
  4. **零除法误差比较**：  
     判断方案 A 与方案 B 谁的标煤单价更低时，不先除后比，而是用 `Decimal` 直接比较交叉乘积 `cost_a * heat_b` 与 `cost_b * heat_a`；标煤单价与 `SO₂` 上限均用乘法不等式判定，彻底避免循环小数截断误差。

---

### 王牌 4：化学监督采样日期规则冻结 + 设备检定提醒行锁去重
- **固定源码**：
  - [chemistry-supervision · `backend/main.py`](https://github.com/lanxinova/smart-power-plant/blob/bcb758471256669b5d808b11250a06c67ba6c6db/projects/chemistry-supervision/backend/main.py)
  - [equipment-inspection · `backend/app/services/calibration.py`](https://github.com/lanxinova/equipment-inspection/blob/cacc7515e00bf64b2572bee44aa2ce7fb5421866/backend/app/services/calibration.py)
- **你必须讲清的 4 个代码细节**：
  1. **六维精确匹配与界限单调性校验**：  
     按 `(medium, point, indicator, unit, condition, basis)` 组合键定位规则，`Rule.bands` 在入库前强制校验 `standard_limit < warning_limit < abnormal_limit`（`lt/le` 反向、`outside` 校验双侧上下限对称顺序），从源头杜绝配反阈值。
  2. **按采样 UTC 日期选版并永久冻结**：  
     样品登记时按 `sampled_at` 对应的 UTC 日期查找 `effective_from <= sample_date` 的最高版本规则并把规则版本冻结进样品记录——后续主管发布新规，绝不会回溯篡改历史合格台账。
  3. **乐观锁与审计同事务**：  
     正式异常流转（立案→上报→复核→批准→归档）同时校验操作角色与 `revision` 版本号，状态更新与审计流水在同一事务内原子写入。
  4. **设备周期检定提醒行锁阶段去重（`PP-130`）**：  
     计量仪表或关键辅机扫描提醒时先对 `Equipment` 行执行写锁更新（`UPDATE equipments SET updated_at=updated_at`），在同一检定周期 `cycle` 内按 `OK → DUE_SOON（临期）→ OVERDUE（超期）` 单调升级推进 `notified_stage`：定时任务重复扫描或双工作进程并发扫描同一阶段均不会重发扰民，复检续期推进 `cycle + 1` 后自动重置下一周期窗口。

---

## 三、三大高频压力追问标准应答

### 追问 1：“这 12 个模块代码量不小，你自己写了多少？用了多少智能编码工具？”
> **高分回答模板**：  
> “我全程把智能协作工具当作高产出的结对开发与回归脚手架来用，但**业务建模、跨系统契约边界、一致性状态机和故障验收标准全部由我主导把控**。  
> 比如工具第一版很容易写出‘超时直接重试’或‘按浮点数 `round` 分摊盘点差额’，是我结合电厂业务场景明确要求改为 **Outbox + 接收端唯一收据冲突返回 409**、**`StocktakeBaseline` 哨兵 + 千分吨整数最大余额法**、以及 **按同记录水分折算收到基硫分和标煤单价**，并在仓库里建了 `progress_tools` 台账杜绝跨会话重复改动。您可以任意挑上面这些模块的文件，我可以现场给您逐行讲清事务锁和失败分支。”

### 追问 2：“项目没有连真实电厂 DCS/SIS，怎么证明不是自嗨玩具？”
> **高分回答模板**：  
> “生产控制网涉及工业安全隔离，个人环境绝不能违规私接，这也是我在文档里明确划出的合规红线。为了在离线环境下把软件可靠性做扎实，我没有停留在 SQLite 单线程手动点页面，而是在 CI 里配置了**真实 PostgreSQL 16 容器并发交错测试**和**双独立应用进程网络丢回执故障注入测试**，并把每个边界（例如账面 FIFO 出场不等于皮带秤物理入炉、经验配风回归不等于因果节煤收益）都写进了契约说明里。”

### 追问 3：“为什么跨系统联动不用现成的 Kafka / RabbitMQ，能效寻优为什么不直接接大模型？”
> **高分回答模板**：  
> “两点都是出于工程选型克制：  
> 第一，厂内边缘侧或中小系统集成经常只有 HTTP 接口而没有运维高可用 MQ 集群的条件，即便上了 MQ 也解决不了**业务库与发消息的原子性（仍需本地 Outbox）**以及**消费端去重（仍需幂等收据表）**，所以我先把最核心的两端事务契约跑通；  
> 第二，大模型擅长规程检索和条款解释（但必须冻结文档版本、页码和原文快照防幻觉），而**煤耗反平衡、水分基准换算、标煤成本和库存约束是严肃的物理与财务算式**，必须交给可测试的确定性引擎和留出评估机制，不达基线就自动降级。”

---

## 四、面试前 15 分钟热身清单

1. 打开浏览器备好两个标签页：
   - 标签页 1：**[在线交互演练台 `power-plant.html#sandbox`](https://lanxinova.github.io/power-plant.html#sandbox)**（共享屏幕时 2 分钟内点完 Outbox、并发盘点、标煤比价三个按钮，直观控场）。
   - 标签页 2：**[主仓 `README.md`](../../README.md)**（展示 Mermaid 12 模块全局架构图与绿灯 CI 证据）。
2. 默念一遍 4 个关键数字与公式：
   - 热值单位换算：`1 kcal = 4.1868 kJ`（`4000 kcal/kg = 16747.2 kJ/kg`）
   - 标准煤折算：`7000 kcal/kg`（`29307.6 kJ/kg`），`标煤单价 = 原煤总成本 × 7000 / 总热量`
   - 收到基硫分折算：`St,ar = St,d × (100 - Mt,ar) / 100`
   - 盘点零尾差分摊：`整数千克 × 1000 + divmod 最大余额法`
