# 2026-12-01 PP-144 燃煤与燃气双条线跨仓契约核验脚手架与自动化 CI

- 仓库：`lanxinova/smart-power-plant`
- 合并 PR：[PR #30](https://github.com/lanxinova/smart-power-plant/pull/30)
- 默认分支提交：`1752bda29cb85c64d5c75a9e9834400f716e88f0`
- 任务编号：`PP-144`

## 交付内容

1. **双条线统一契约核验脚本**：
   - 新增 `scripts/verify_cross_plant_contracts.py`（纯 Python 标准库实现，支持独立向量校验及 `--live-repos` 本地兄弟仓源码实时一致性比对）。
   - **燃煤条线**：核验 `yard-accounting/v1` `SHA-256` 验签与篡改拦截、多批次 FIFO 精确 `Decimal` 加权热值（`kcal/kg` -> `kJ/kg`）与 `7000 kcal/kg` 标煤单价换算、以及建议归因负荷/热值干扰置零不变量。
   - **燃气条线**：核验 `gas-metering-lineage/v1` `SHA-256` 验签与篡改拦截、`MJ/Nm³` 与 `kJ/Nm³` 双单位一致性、`0/15/20℃` 参比温度折算热输入守恒（$V_n \cdot \text{LHV}$）及 ISO 2314 / 联合循环效率与沃泊 ±5% 稳燃校核。
2. **自动化测试与 CI 工作流**：
   - 新增 `tests/test_cross_plant_contracts.py`（并入全仓 `unittest` 套件，总计 29 项）与 `.github/workflows/cross_plant_contracts.yml`。

## 验证证据

- 本地 `python -m unittest discover -s tests -q`（29/29 通过）、`python scripts/verify_cross_plant_contracts.py --json --live-repos ...`（含本地兄弟仓 `gas_repos_digest_parity: PASS`）通过。
- 远端 PR #30 与 `main` 默认分支 `cross_plant_contracts` CI 全部通过。

## 明确边界

- 全部契约向量均为离线合成样本，不连接现场 DCS/SIS/AGC 或电力现货/贸易结算系统。
