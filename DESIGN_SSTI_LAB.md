# SSTI-lab 设计备忘

## 目标

在单进程 Flask 内挂载多种服务端模板引擎，共用 **关卡 id**、**WAF 链**、**练习/上帝模式**、**预览与 `/api/render`**，便于对比 Jinja2、Mako、Tornado 等语法与绕过面。

## 已注册引擎

当前已注册 **`jinja`**、**`mako`**、**`tornado`**。新增引擎时：

1. 在 `app/challenges/` 下实现与现有关卡 id `0`–`12` 对齐的 `Challenge` 列表（含盲关 `level_id == "2"` 与 `routes.py` 的 `correct`/`wrong` 约定）。
2. 在 `app/challenges/registry.py` 的 `ENGINE_CHALLENGES` 中注册。
3. 在 `app/routes.py` 的 `api_engines` 标题表中补充展示名。
4. 增加 `static/snippets/<engine>-payloads.json`，并在 `static/app.js` 的 `drawerTitleForEngine` 中增加抽屉标题（若需要）。
5. 可选：`docs/<ENGINE>_SOLUTIONS.md` 与冒烟脚本。

## 渲染与回显

统一使用 `RenderResult` 与 `plain_text_output`，减少 HTML 实体与引擎差异带来的回显噪声；各引擎在 `render()` 内自行捕获异常并写入 `error` / `exception_type`。
