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
