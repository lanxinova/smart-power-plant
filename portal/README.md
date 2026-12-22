# 电厂运行中心

## PP-147 · 从一个入口读取十二个专业

本地演示使用独立进程，运行下列命令后打开 http://127.0.0.1:18860 。

```sh
python -m pip install -r portal/requirements.txt
python -m portal.accounts
python -m uvicorn portal.app:load --factory --host 127.0.0.1 --port 18860
```

首次运行生成 `portal.local.json`，缺少服务配置时页面明确标注未接入。仅在本机 HTTP 调试时可以设置顶层 `"secure": false`。默认使用 HTTPS Secure Cookie，跨主机请先配置 HTTPS 和可信的 Host 校验。文件中含下游密码，只允许服务进程读取，切勿提交。

`users` 中每个用户通过 `modules` 限定专业范围，角色为 viewer 或 operator。服务端对每次读取再次核对权限。可用 `portal.accounts.account(name, password, ["water"], "viewer")` 生成受限账号对象。修改后重启生效。会话限时八小时，退出立即撤销，进程重启全部失效，演示只支持一个 worker。

`services` 的键和只读路径见 [catalog.py](catalog.py)。例如在同一私有网络接入化学监督时，使用对应 viewer 账号的真实配置替换示意值。

```json
{"chemistry":{"url":"http://chemistry:8000","username":"viewer","password":"<由部署者生成>"}}
```

浏览器只持有门户会话。门户核验用户授权，再通过固定路径以专业只读账号调用原服务。十个业务仓分别使用表单或 JSON 登录，化学和制水使用 Basic。返回值只投影允许的指标，原始样本、口令和上游令牌不会下发给浏览器。接口错误与未配置分别显示，空测值不转为 0。接收时间是门户读取时间。

此范围提供十二个专业汇总页的统一登录，原系统各自的编辑界面与审批权限保持独立。门户日志记录访问者与专业，原系统看到服务账号。不要把它作为企业身份联邦或跨系统审批授权。仅限隔离模拟环境。

## 验证

```sh
python -m unittest discover -s portal/tests -v
python -m pip install playwright
python -m portal.browser
```

单元测试使用模拟传输。浏览器验收要求本机 Chrome、十二个可访问的模块及 operator 账号，可用 PLANT_BROWSER 指定 Playwright 通道。

## PP-148 至 PP-150 · 运行驾驶舱

在导航中选择「运行驾驶舱」，点击功率卡片或选择测点。接口 `GET /api/telemetry?scenario=normal&count=60` 按 UTC 五秒边界连续生成模拟值，图表显示本机时间。可选 cooling（循环水异常）、loss（燃机失联）。回放按钮定位到上一演练周期的第 5 分钟，前 5 分钟按钮移动窗口，返回实时恢复刷新。可通过 end 指定过去按五秒对齐的 Unix 秒，count 为 1 至 120。

`plant-points/v1` 的 P01.设备.测点 对应 [字典](telemetry.py)。每个点含设备编码、专业、物理量、单位、量程和 DCS-SIM 或 SIS-SIM 来源。每帧包含 UTC、Unix 秒和测点值及质量，FAULT 为空值。毛出力由燃煤机组、燃机和汽机相加，任一分量故障时毛出力一并标记无效，缺专业授权也不展示合计。数值按时间确定性生成，回放是重算仿真，未采集历史现场数据。每 10 分钟循环的场景只影响本次查询，不会更改业务台账。
