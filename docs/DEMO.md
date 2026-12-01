# 10 分钟求职演示路线（2026-12-01 版）

面向发电集团数科、电力信息化、工业软件后端研发及数据安全治理岗位。全流程使用模拟设备、虚构规程与合成数据，先坦诚说明个人主导的业务建模/一致性边界与协作工具辅助范围，再用可复核的交互、界面与自动化证据说话。

---

## 模式一：远程视频面试“零依赖 5 分钟极速控场”（最推荐共享屏幕）

无需在面试现场临时编译或担心端口冲突，直接浏览器双标签页完成高密度展示：

1. **0–1 分钟 · 全厂 12 模块全局观**  
   打开主仓 [README.md](../README.md)，指着 **Mermaid 全厂架构图** 一句话定调：  
   *“我围绕电厂燃料、煤场、点检、安全、化学和能效做了 12 个解耦模块，重点不在于堆表单，而在于解决弱网重传建重单、并发盘点吞库存、标煤与环保口径混算、以及规程升版污染历史台账四个真实痛点。”*
2. **1–3.5 分钟 · 在线交互式故障演练台现场点按**  
   切换到 **[https://lanxinova.github.io/power-plant.html#sandbox](https://lanxinova.github.io/power-plant.html#sandbox)**：
   - **点按 Tab 01（Outbox 丢回执）**：先点“丢弃首次 ACK”，再点“重放原消息”，对比“无收据裸重试生成 2 张隐患单”，直观讲清 `SafetyOutbox + IntegrationReceipt` 幂等与 `409` 冲突拦截。
   - **点按 Tab 02（盘点并发 409）**：点“建盘点单 → 并发出场 -12.500t → 审批旧单报 409 → 重盘千分吨守恒”，讲清 `StocktakeBaseline` 哨兵与整数千克 `divmod` 最大余额法。
   - **拖动 Tab 03（四维配煤算账滑块）**：实时展示为什么低原煤吨价批次在折算 **7000 kcal/kg 标煤单价（元/tce）** 和 **6% 基准氧净烟气 SO₂（≤35 mg/Nm³）** 后被精准识别拦截。
3. **3.5–5 分钟 · 展示真实运行实拍并跳入固定源码行**  
   向下滚动到 **`LIVE UI GALLERY`** 展示煤场 ECharts 大屏与 `/blend-compare` 真实前后端实拍图，随后点击任意案例上方的 **源码按钮** 直接在 GitHub 打开对应 Python 事务代码任由面试官追问。

---

## 模式二：本地实机终端 + 网页端到端复现（适合深度技术二面）

提前在本地准备以下两个已验收固定基线，10 分钟内既看自动断言报告、又看真实前端操作：

| 模块 | 固定验证提交 | 展示重点 |
|---|---|---|
| `equipment-inspection` | `cacc7515e00bf64b2572bee44aa2ce7fb5421866`（PR #20） | 35 项点检重传/409/派工驳回验收审计脚本 + 规程条款快照 + 周期检定提醒行锁去重（`0007_calibration_reminders`） |
| `coal-yard-management` | `d441abbd3723c329c0d15741f70ccfb00ec7f0d4`（PR #9） | 煤场 ECharts 监控总览 + `/blend-compare` 单次快照四维配煤（库存/热值/7000 大卡标煤单价/净烟气 SO₂） |

### 第 1 步（2 分钟）：一条命令跑通 35 项点检与权限冲突证据

在 `equipment-inspection/backend` 目录执行：

```bash
python interview_demo.py --output interview-evidence-run.json
```

脚本在隔离临时 SQLite 库中自动跑完 35 项断言并输出 `status: passed`：
- B 级设备录入 `SEVERE` 生成 `MAJOR` 缺陷、健康度 `100 → 92`；
- 相同点检员重传同一记录只保留 1 条记录与 1 张缺陷，健康度不重复扣减；
- 篡改发现内容重传返回 `HTTP 409`，原记录保持不变；
- `viewer` 录入与 `inspector` 派工均返回 `403`；主管驳回重修再验收后恢复 `RUNNING`（健康度 `98`），审计日志完整记录 `defect.assign`、`defect.verify_reject`、`defect.verify_pass`。

### 第 2 步（4 分钟）：浏览器实机操作煤场四维配煤试算页

在 `coal-yard-management` 分别启动后端（`8001`）与前端（`5174`）：

```bash
# 终端 1：初始化模拟数据并启动后端
cd backend
python seed_data.py
python -m uvicorn app.main:app --host 127.0.0.1 --port 8001

# 终端 2：启动前端工作台
cd frontend
npm run dev -- --host 127.0.0.1 --port 5174
```

使用演示账户 `admin / admin123` 登录 `http://127.0.0.1:5174`：
1. **仪表盘（`/dashboard`）**：展示 5 个堆区利用率、煤种占比、超 30 天红牌库龄与 24h 高温预警。
2. **配煤比价试算（`/blend-compare`）**：点击“执行同快照配煤与比价试算”，现场演示纯高硫高卡方案因 **净烟气 SO₂ 超过 35 mg/Nm³** 被标红拦截，而双煤种掺烧方案同时满足稳燃热值、超低排放裕度且折合标煤单价更低。

### 第 3 步（4 分钟）：按岗位方向收尾与坦诚边界

| 面试官关注维度 | 指向哪份代码或证据作答 |
|---|---|
| **分布式与跨服务一致性** | [plant-safety `integration.py`](https://github.com/lanxinova/plant-safety/blob/6f12503f00fdd485a55e737f17d08e8ff8b833f0/backend/app/api/integration.py) 唯一收据 + SHA-256 指纹 + 8 次 `IntegrityError` 回滚重试环；[双进程丢回执证据](../progress/evidence/2026-10-14-procurement-safety.md) |
| **数据库锁与并发精度** | [coal-yard `stocktake.py`](https://github.com/lanxinova/coal-yard-management/blob/d441abbd3723c329c0d15741f70ccfb00ec7f0d4/backend/app/api/stocktake.py) `StocktakeBaseline` 哨兵 + 千分吨整数最大余额法；[equipment `calibration.py`](https://github.com/lanxinova/equipment-inspection/blob/cacc7515e00bf64b2572bee44aa2ce7fb5421866/backend/app/services/calibration.py) 行锁检定提醒去重 |
| **业务规程与智能边界** | [chemistry `main.py`](../projects/chemistry-supervision/backend/main.py) 按采样 UTC 日期冻结标准版本；[能效留出评估与降级](https://github.com/lanxinova/coal-unit-efficiency/blob/a214bfddd79236f4bd9930899344c7b08e0b0db2/backend/app/algorithms/combustion_optimizer.py) |

更详细的逐行代码讲稿与三大高压追问回答模板，请直接配合 [《4 段核心源码逐行拆解与高压追问手册》](../progress/docs/INTERVIEW-CODE-WALKTHROUGH-20261201.md) 练习。早期阶段版本记录仍归档于 [RELEASE-STOCKTAKE-20261004.md](RELEASE-STOCKTAKE-20261004.md)。
