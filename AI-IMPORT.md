# Smart Power Plant · AI 源码导入指南

把这份文件发给 AI 编程助手，再告诉它要处理的模块和目标。作品集由一个总览仓、十个业务仓以及总览仓内的两个化学子项目组成。从一项任务涉及的源码开始导入即可。

## 可直接复制给 AI 的开场指令

> 请接手 lanxinova 的 Smart Power Plant。我的任务是【填入目标】，涉及【填入模块】。使用这份 AI-IMPORT.md 找到总览仓和目标仓。先读总览仓 AGENTS.md、progress/AGENTS.md、SUMMARY.md、CURRENT.md、TASKS.md，以及目标仓自己的 AGENTS.md（如有）。确认读到的 Git 提交、现有功能和本轮范围后，再沿源码入口核查。修改后按目标仓命令验证。报告变更文件、实际测试结果和仍待验证的部分。沿用虚构数据和离线工作流。

已有明确模块时，直接打开 [每项目 AI 交接清单](AI-HANDOFF.md)。

## 读取顺序

1. 打开主仓 [AGENTS.md](https://github.com/lanxinova/smart-power-plant/blob/main/AGENTS.md) 和 [progress/AGENTS.md](https://github.com/lanxinova/smart-power-plant/blob/main/progress/AGENTS.md)。它们规定任务认领、检查点和证据记录。
2. 读 [SUMMARY.md](https://github.com/lanxinova/smart-power-plant/blob/main/progress/SUMMARY.md)、[CURRENT.md](https://github.com/lanxinova/smart-power-plant/blob/main/progress/CURRENT.md) 和 [TASKS.md](https://github.com/lanxinova/smart-power-plant/blob/main/progress/TASKS.md)。从 [RELEASES.json](https://github.com/lanxinova/smart-power-plant/blob/main/progress/RELEASES.json) 及相应日志找固定交付证据，规划看 [ROADMAP.md](https://github.com/lanxinova/smart-power-plant/blob/main/progress/ROADMAP.md)。有命令行时可在主仓用 `python -m progress_tools --repo lanxinova/smart-power-plant resume` 获取当前交接。
3. 到下表定位目标仓。先读仓内 README、AGENTS.md 和相关 CI，再顺着界面或 API 查业务逻辑、模型、迁移与测试。接续开发使用默认分支最新代码并记录实际 SHA；复查历史行为使用指定发布 SHA。本表快照为 2026-11-30 读取的默认分支源码，交付测试范围以发布记录为准。
4. 如果目标 AI 无法打开 GitHub，把主仓的导入指南和工作记忆、目标模块源码以及测试配置作为附件交给它。保留相对目录结构和提交 SHA。附件使用跟踪的源码和虚构示例，排除本机配置、密钥、数据库、上传目录和真实数据。

## 仓库与源码入口

主仓使用 [lanxinova/smart-power-plant](https://github.com/lanxinova/smart-power-plant) 的 `main`。下面的 SHA 用于快速复现本轮导入时看到的源码。

| 仓库 | 默认分支 | 固定源码 SHA | 优先查找 |
|---|---|---|---|
| equipment-inspection | main | 847be67104478cf79e58f12a0dfa98071346f9b5 | 设备点检、规程引用、检定提醒去重与故障预测校准前端/后端工作台，`backend/app/services/risk_calibration.py`、`backend/app/api/predictive.py`、`frontend/src/pages/PredictiveMaintenance.tsx`、`frontend/src/utils/predictiveCalibration.ts` |
| plant-safety | main | 08a34543f87a86651e898c315749df59c6ee3e8e | 燃料与化学作业核查、未落实措施幂等转隐患及整改追溯，`backend/app/api/fuel_safety.py`、`chemical.py`、`safety_checks.py`、`hazards.py` |
| emission-monitoring | master | 7c4329e908fed274e8911149e0e4176e7a03022f | 排放监测和脱硫废水化验，`backend/app/api/readings.py`、`standards.py`、`lab.py` |
| coal-quality-monitor | main | bca3cea5d4a6030b36c6d5b852f36ae7d52e639b | 煤质化验、采制样交接链与检定快照，`backend/app/api/samples.py`、`tests.py`、`batches.py`、`backend/app/services/sample_custody.py` |
| coal-yard-management | master | 343bb669739f7a6bf68df89de4102e475e6e6ac2 | 出入库、盘点、滚动库存预测、防二次扣账作业记录与六维配煤（化验/标煤成本/SO2/稳燃Vdaf/氧量NOx），`backend/app/api/forecast_ops.py`、`blend.py`、`backend/app/services/blend_combustion.py` |
| coal-transport-monitor | main | 97177a7539af8506de886d9b30e6f33c5b1ffcf9 | 运输与异常，仓内 `README.md`、`backend/`、`frontend/` |
| fuel-procurement | main | a65210651d546d817cb52570777056a343e034b5 | 供应商、合同与采购订单，仓内 `README.md`、`backend/`、`frontend/` |
| coal-unit-efficiency | master | f6f4e7dfe65a8cf235cb0cdc9a75157d8854c87d | 燃煤机组能效、煤场出场FIFO消耗血缘、电价负荷检修燃料协同与归因反馈全栈工作台，`backend/app/services/economic_dispatch.py`、`outcome_feedback.py`、`frontend/src/pages/DispatchCompare.tsx`、`Optimization.tsx` |
| gas-fuel-metering | main | 75cef1ce8f8127401161e12deba60daa4c1537a8 | 燃气计量、气相色谱热值与 `gas-metering-lineage/v1` 全栈血缘导出，`backend/services/fuel_lineage_export.py`、`backend/routers/integration.py`、`frontend/src/pages/LineageExportPage.tsx` |
| gas-turbine-performance | main | 0057494a682a559e015c4601bfd1d9b28eb9e6b9 | 燃机与联合循环性能、`gas-metering-lineage/v1` 全栈验签试算与出力跨仓接口，`backend/app/services/gas_lineage_preview.py`、`backend/app/routers/integration.py`、`frontend/src/pages/GasLineagePreview.tsx` |
| askdoc | main | 9e2da822b95d4d0f04e20621af9253a5a7e0f796 | 已暂停迭代。需要查阅既有条款格式时读 `ask_doc.py`、`clause_store.py` |

主仓内的两个子项目随主仓一起导入：

- 化学监督的版本化标准、样品、仪表比对和异常闭环见 `projects/chemistry-supervision/`。从项目 README、AGENTS.md、`backend/main.py` 与 `frontend/src/main.tsx` 开始。发布与证据见 [PP-122 至 PP-125](https://github.com/lanxinova/smart-power-plant/blob/main/progress/logs/2026-11-30-PP-122-chemistry.md)。
- 制水的虚构制水线、双库台账、角色权限、异常闭环与趋势看板见 `projects/water-treatment-management/`。从项目 README、AGENTS.md、`backend/main.py`、`frontend/src/main.tsx` 和 `analysis.py` 开始。发布与证据见 [PP-126](https://github.com/lanxinova/smart-power-plant/blob/main/progress/logs/2026-11-30-PP-126-water.md) 与 [PP-137](https://github.com/lanxinova/smart-power-plant/blob/main/progress/logs/2026-12-01-PP-137-water-workbench.md)。

## 导入命令

在空工作目录执行以下命令，先取主仓。其他业务仓用表中的名称按需克隆。示例固定设备点检源码，便于复查化学定期工作交付；日常开发应从最新默认分支创建工作分支。

```bash
git clone https://github.com/lanxinova/smart-power-plant.git
git -C smart-power-plant rev-parse HEAD
git clone https://github.com/lanxinova/equipment-inspection.git
git -C equipment-inspection switch --detach bf3084c75fdf45a6447fdf02ca0eb2dbb87dcbd7
```

使用仅支持上传的 AI 时，可在目标仓运行 `git archive --format=zip --output=../module-source.zip HEAD`，并附上 `git rev-parse HEAD` 的结果。导出前核对跟踪文件。主仓文档和目标仓 ZIP 可以分别上传。

## 验证与使用边界

- 主仓用 `python -m unittest discover -s tests -q` 和 `python -m progress_tools check --offline`。已发布证据用 `python -m progress_tools --repo lanxinova/smart-power-plant check --remote` 核对。
- 化学监督在子项目的 `backend/` 按 README 安装依赖后运行 `python -m pytest -q`，前端在 `frontend/` 运行 `npm ci && npm run build`，完整演示用项目的 Compose。
- 制水在子项目目录可运行 `python -m unittest -v` 和 `python analysis.py demo.json`，也可在 `backend/` 运行 `python -m pytest -q`、在 `frontend/` 运行 `npm ci && npm run build` 或通过 `docker compose` 启动完整工作台。
- 跨仓改动优先读取接口双方各自的 README、固定发布证据和契约测试。离线培训、只读分析和辅助管理使用虚构资料，现场执行依据批准的规程、两票与授权。生产控制网络和实际设备接入在本作品集范围之外。
