# 制水管理离线分析 · AI 交接

项目随 `lanxinova/smart-power-plant` 主仓导入。先读 [模块 AGENTS.md](AGENTS.md)、[公式与演示](README.md) 和 [PP-126 验收记录](../../progress/logs/2026-11-30-PP-126-water.md)。首版合并提交为 `a98ecfe182edfe59c4afbddd50d0f13926c51c20`。

## 从哪条链路读代码

虚构拓扑与班次 JSON → 核对设备、班次、状态和水量 → 汇总回收率、单位产水直接成本 → 对比同工况膜指标 → 输出 JSON 报告。

| 改动 | 入口 |
|---|---|
| 命令、输入校验、成本及膜指标 | [analysis.py](analysis.py) |
| 数据结构及双班样例 | [demo.json](demo.json) |
| 汇总、异常输入与重叠班次回归 | [test_analysis.py](test_analysis.py) |

汇总回收率和单位成本使用累计体积作分母。零产水、停运、缺测或工况不同按 README 的约定处理。现有程序是 Python 标准库 CLI，数据库、权限、网页和正式膜阈值仍按中央路线图推进。

从本目录运行 `python -m unittest -v` 与 `python analysis.py demo.json`。复算合格产水 225 m³、回收率 75%、直接成本 112.50 元、单位成本 0.50 元/m³，并核对同工况首班相对渗透率 80%。
