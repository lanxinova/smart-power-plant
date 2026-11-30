# 制水离线分析模块接续

先读 [主仓 AGENTS.md](../../AGENTS.md)、[AI 导入指南](../../AI-IMPORT.md)、[本模块 README](README.md) 与 [PP-126 验收](../../progress/logs/2026-11-30-PP-126-water.md)。

- `analysis.py` 是命令行入口和指标计算，`demo.json` 给出数据结构，`test_analysis.py` 锁定公式和输入校验。
- 保持总量汇总口径。回收率和单位产水直接成本从累计体积计算。相对渗透率只在状态、工况和测值满足约定时输出。
- 从本目录运行 `python -m unittest -v` 和 `python analysis.py demo.json`。修改计算时核对测试和 README 中的手工算式。当前是虚构单线的离线工具，数据库、权限和网页台账按主仓任务接续。
