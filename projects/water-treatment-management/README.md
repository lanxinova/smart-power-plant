# Water Treatment Management · 制水管理工作台

离线培训与辅助管理工作台，保留纯标准库离线 CLI（`analysis.py`）并扩展双库持久化台账、基础角色隔离、膜渗透率/回收率异常复核闭环与趋势看板。设备编码、班次流量、膜基线及费率均为虚构示例，无现场 PLC/DCS 协议适配器。

## 本地容器化演示

本目录运行 `docker compose up --build -d`，浏览器打开 http://127.0.0.1:8095 。演示角色账号为 `supervisor`、`operator`、`reviewer`、`viewer`，演示密码为对应角色名加 `-demo`（后端可通过 `WATER_SUPERVISOR_PASSWORD` 等环境变量覆盖；关闭 `WATER_DEMO` 后未配置口令的角色拒绝登录）。

1. 以主管（`supervisor`）创建示例超滤制水线 `LINE-SIM-UF01`，保存拓扑连通校验、同工况膜基线（通量/跨膜压差与预警/异常界限）及费率。
2. 以运行员（`operator`）登记带时区班次：系统按 `0.001 m³` 误差校验进水、合格产水与排放闭合，拦截同线重叠时间段班次，自动计算累计回收率、直接成本、单位合格产水成本及同工况相对渗透率。
3. 当同工况相对渗透率或运行回收率低于设定界限时，同事务自动开启异常单；由运行员提交反洗/药洗处置措施，再由复核员（`reviewer`）或主管基于乐观锁 `revision` 复核销号或退回重整。
4. 只读角色（`viewer`）可查看汇总与趋势图；仅复核员与主管可查阅 `/api/audit` 写入留痕。

## 离线脚本与开发验证

- 标准库离线分析（向后兼容）：在本目录运行 `python analysis.py demo.json` 与 `python -m unittest -v`。
- 后端台账与权限回归：在 `backend` 目录安装 `requirements.txt`、`pytest`、`httpx` 后运行 `python -m pytest -q`（配置 `WATER_TEST_DATABASE_URL` 可在隔离 PostgreSQL schema 下复跑）。
- 前端看板构建：在 `frontend` 目录运行 `npm ci && npm run build`。

| 指标 | 口径 | 示例结果 |
|---|---|---|
| 回收率 | 累计合格产水 ÷ 累计进水 | 225 ÷ 300 = 75% |
| 直接成本 | 电量 × 电价 + 进水费 + 排放费 + 耗材费用 | 112.50 元 |
| 单位产水成本 | 直接成本 ÷ 合格产水（零产水时为空） | 0.50 元/m³ |
| 相对渗透率 | 当前通量/压差 ÷ 同工况基线通量/压差（停运、缺测或异工况为空） | 首班 80%，次班工况不同 |
