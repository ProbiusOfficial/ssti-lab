# Tornado 关卡：读 `/flag` 与绕过提示

说明：

- 容器内 Flag 在 **`/flag`**（见 `README.md`）。本地若无该文件，可把路径改成任意可读文件做语法验证。
- 本靶场使用 **`tornado.template.Template(用户字符串).generate(**kwargs)`**：每次新建 `Template`，**不经** `RequestHandler.render` + `Loader` 的磁盘模板缓存。CTF 常见题里若模板来自文件，`Loader` 可能缓存编译结果，改磁盘仍渲染旧内容；**不要**把该现象误套到本 API 的「字符串直编」模式。详见仓库剪存 [`../../tornado-ssti.md`](../../tornado-ssti.md)（相对本文件位于 `20260417/tornado-ssti.md`）相关段落。
- `generate()` 默认命名空间含 **`escape`（指向 `xhtml_escape`）**、`json_encode`、`datetime`、`_tt_utf8` 等；kwargs 会合并进同一命名空间。本应用额外注入 **`request`**（Flask）与轻量 **`handler.get_argument`**（委托到 `request.values`）。
- 渲染结果为 **`bytes`**，服务端按 UTF-8 解码后经 `plain_text_output` 回显（与 Jinja 侧策略一致）。

---

## L1（id 0）— 无过滤

```text
{{ open('/flag').read() }}
```

（若环境无 `open` 暴露，可改用 `escape.__globals__['__builtins__']` 等公开链思路，参见下文延伸阅读。）

---

## L2（id 1）— 拦截 `{{`

整段不能出现子串 **`{{`**。可查阅剪存与 [lamaper：Tornado SSTI](https://lamaper.github.io/posts/tornado-ssti/) 中的语法面（如 `{% ... %}` 控制流、编码/拼接等），此处不展开唯一解。

---

## L3（id 2）— 盲渲染

任意**可成功编译并生成**的模板即可返回 `correct`，例如字面量 `ok`。读 flag 在练习模式无回显；上帝模式查看「本应输出」。

---

## L4–L7（id 3–6）

与 Jinja/Mako 同级：**禁止 `[]` / 引号 / `_` / `.`** 等。Tornado 仍可在约束下组合 `chr`、`{% set %}`、`handler` 等，具体链随过滤组合而定。

---

## L8（id 7）— 关键字子串黑名单

与 Jinja 相同子串集。注意子串匹配：**`open` 会命中 `popen`** 等，需换用不含黑名单子串的模块或调用形式（例如 `__import__('subprocess').getoutput(...)` 一类需自行检查是否命中 `data`/`attr` 等）。

---

## L9 起（id 8+）

「禁数字」、前缀噪声、组合过滤、强字符集、扩展黑名单等与 Jinja 同级；完整无数字/无点链随环境差异大，需结合公开 writeup 自行拼接。

---

## 延伸阅读（中文 / 笔记）

- 仓库剪存（含补天原文链接与飞书剪存说明）：[`20260417/tornado-ssti.md`](../../tornado-ssti.md)
- [lamaper：Tornado SSTI](https://lamaper.github.io/posts/tornado-ssti/)
- [Tr0y SecMap：SSTI（Tornado 小结）](https://www.tr0y.wang/2022/08/05/SecMap-SSTI-tornado/#总结)
- [Tornado 官方：template 模块](https://www.tornadoweb.org/en/stable/template.html)

---

## 侧信道与不鼓励项

剪存中提到的 **`request.connection.write` / `stream.write`** 等可能干扰 HTTP 连接或产生噪声；本靶场文档仅作背景说明，**不作默认题面鼓励**。
