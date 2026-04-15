# Hello-CTF SSTI-lab

单容器 **Flask** 多引擎服务端模板注入（SSTI）练习靶场：

**Jinja2**（`render_template_string`，分级 WAF）与 **Mako**（`mako.template.Template`，同级 13 关 WAF 链）。前端引擎切换后关卡与 Payload 抽屉联动。

![image-20260415213140992](./assets/image-20260415213140992.png)

## 警告

仅用于 **隔离实验/教学环境**。容器内开启 **可写 ttyd（`/terminal/`）** 与 **无沙箱模板执行**，勿对公网裸奔。

## 运行

```bash
docker compose up --build
```

默认映射：`http://127.0.0.1:8081`（环境变量 `SSTI_LAB_PORT` 可改）。

## 环境变量（Flag 优先级与 sqli-lab 一致）

1. `DASFLAG`
2. `FLAG`
3. `GZCTF_FLAG`
4. `STATIC_FLAG`（默认 `HelloCTF{ssti_lab}`）

启动时写入容器内 **`/flag`**。应用内通过 SSTI 读取该文件即可验证利用链。

## 管理

- **重置 Flag 文件**：`POST /api/admin/reset`，请求头 `X-Reset-Token: <RESET_TOKEN>`。需在 compose 中配置 `RESET_TOKEN`。
- **健康检查**：`GET /healthz`

## 本地开发（无 Docker）

```bash
pip install -r requirements.txt
set FLASK_APP=wsgi:app
flask --app wsgi:app run --debug
```

Windows PowerShell 可用 `$env:FLASK_APP="wsgi:app"`。

## API 摘要

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/engines` | 已注册引擎列表 |
| GET | `/api/levels?engine=jinja` | 关卡列表与描述 |
| GET | `/api/template-preview` | query：`engine,level,mode,template` |
| POST | `/api/render` | JSON body：`engine,level,mode,template` |
| GET | `/api/god/source` | query：`engine,level` |

## 设计说明

工程习惯（双模式、预览与执行同源、上帝源码、单端口、compose Flag）与 [`../sqli-lab/DESIGN_FROM_SQLI_LAB.md`](../sqli-lab/DESIGN_FROM_SQLI_LAB.md) 的 **靶场壳子** 对齐；**题目模型为 SSTI/WAF 绕过**，不与 SQL 注入题型类比。详见本目录 [`DESIGN_SSTI_LAB.md`](DESIGN_SSTI_LAB.md)。

## 扩展 Payload 文档

前端抽屉按引擎加载 `static/snippets/<engine>-payloads.json`（如 `jinja-payloads.json`、`mako-payloads.json`）。

可自行替换或增补；

亦可参考Hello-CTF `docs/hc-web/ssti.md`。

## 多引擎

已注册 **jinja**、**mako**。Tornado / Django 仍可按 `DESIGN_SSTI_LAB.md` 在同一进程内扩展。

Mako 各关读 `/flag` 的参考解与可解性说明见 [`docs/MAKO_SOLUTIONS.md`](docs/MAKO_SOLUTIONS.md)。

## 致谢

jinja部分的关卡内容基于 [Xenny-sstilabs](https://github.com/X3NNY/sstilabs)。