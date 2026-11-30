# 化学专业需求差距与开发顺序

|已核查基线|复用点|差距与验收|
|---|---|---|
|coal-quality-monitor e814f6b · services/measurements.py、api/tests.py|化验所需字段、非有限值拦截、按批次追溯|煤质字段与水汽单位不通用。新模型按样品编号、测点和规则版本查回每次判定；用缺失、NaN、单位错误与重复提交验证。|
|equipment-inspection 29ea419 · scheduler.py、api/tasks.py|班次/周期、冻结任务、异常录入建缺陷|检查实际触发时钟，增加累计运行时间和人工条件事件；验证去重和仪表异常缺陷关联。|
|plant-safety 36d603c · api/safety_checks.py、hazards.py|措施检查、转隐患、整改复核|化学作业风险与危化品台账需建立关联。用虚构物料验证越权、核查和整改入口。|
|emission-monitoring 72ca778 · api/standards.py、readings.py|现有排放标准、在线读数|脱硫化学监督、废水离线检测与气态排放分开记录，验证类别、单位、来源、权限。|

优先交付 chemistry-supervision：FastAPI + SQLAlchemy、迁移、React/TS、PostgreSQL Compose；人工样品、版本化标准、质量/预警/异常判定、分级期限、复核审批与归档。独立仓创建返回 403，先以主仓 projects/chemistry-supervision 独立目录交付。所有数据为离线培训模拟。油质监督和仪表比对按实际测试记载。
water-treatment-management 保持规划：虚构工艺与实体标识、人工运行台账、离线膜健康评价与制水成本假设。askdoc 停止迭代；规则内保存来源标识和条款号。
