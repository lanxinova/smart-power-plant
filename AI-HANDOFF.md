# 数智化电厂总览 · AI 交接

本仓负责作品集、跨仓交接和发布证据。先在 [AI-IMPORT.md](AI-IMPORT.md) 选仓与检出源码，再从 [CURRENT.md](progress/CURRENT.md) 查看当前重点，从 [TASKS.md](progress/TASKS.md) 核对已覆盖范围。修改跨仓接口时，同时读供应方与消费方文档。

## 每项目交接文档

| 项目 | 给 AI 的 Markdown |
|---|---|
| 设备点检与缺陷 | [equipment-inspection](https://github.com/lanxinova/equipment-inspection/blob/cacc7515e00bf64b2572bee44aa2ce7fb5421866/AI-HANDOFF.md) |
| 作业安全与危化品 | [plant-safety](https://github.com/lanxinova/plant-safety/blob/18e5892a8a70a119281bf4d0ff0f74bfdaaeb909/AI-HANDOFF.md) |
| 排放与化验 | [emission-monitoring](https://github.com/lanxinova/emission-monitoring/blob/dc267f1c1e555883979d70b3f5fe545634c4b5d4/AI-HANDOFF.md) |
| 煤质化验 | [coal-quality-monitor](https://github.com/lanxinova/coal-quality-monitor/blob/8284ef3bef6a9bd313dddff657172a3bea567fdf/AI-HANDOFF.md) |
| 煤场管理 | [coal-yard-management](https://github.com/lanxinova/coal-yard-management/blob/d441abbd3723c329c0d15741f70ccfb00ec7f0d4/AI-HANDOFF.md) |
| 煤炭运输 | [coal-transport-monitor](https://github.com/lanxinova/coal-transport-monitor/blob/edeb51d69003436a19a7f70ed21ec9f73580bfcd/AI-HANDOFF.md) |
| 燃料采购 | [fuel-procurement](https://github.com/lanxinova/fuel-procurement/blob/ef6ac1e2a19209a28bdf1e757d24ac649b7eb929/AI-HANDOFF.md) |
| 燃煤机组能效 | [coal-unit-efficiency](https://github.com/lanxinova/coal-unit-efficiency/blob/fd868bed634bbfa026acd07614e9f3847532c7ce/AI-HANDOFF.md) |
| 燃气计量 | [gas-fuel-metering](https://github.com/lanxinova/gas-fuel-metering/blob/dad024aacb38cb68aee8570a112dd8e6226229e5/AI-HANDOFF.md) |
| 燃机性能 | [gas-turbine-performance](https://github.com/lanxinova/gas-turbine-performance/blob/ebd90b2858fd33ab3801fdddd0a29f5c6c3dfc42/AI-HANDOFF.md) |
| 化学监督 | [chemistry-supervision](projects/chemistry-supervision/AI-HANDOFF.md) |
| 制水管理 | [water-treatment-management](projects/water-treatment-management/AI-HANDOFF.md) |

[askdoc 条款格式](docs/ai-handoff/askdoc.md) 保留为历史参考。拟建项目的范围和状态见 [ROADMAP.md](progress/ROADMAP.md)。

## 核验与写回

模块核验命令见对应交接文件。主仓用 `python -m unittest discover -s tests -q`、`python -m progress_tools check --offline` 及远端发布索引检查。接续与收尾规则见 [AGENTS.md](AGENTS.md) 和 [progress/AGENTS.md](progress/AGENTS.md)。
