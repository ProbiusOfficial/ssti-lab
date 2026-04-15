from __future__ import annotations

from typing import Any

from flask import current_app, g, get_flashed_messages, has_request_context, request, session, url_for
from mako.template import Template

from app.challenges.common import RenderResult, plain_text_output


def _mako_render_kwargs() -> dict[str, Any]:
    if not has_request_context():
        return {}
    rv: dict[str, Any] = {
        "request": request,
        "session": session,
        "g": g,
        "url_for": url_for,
        "get_flashed_messages": get_flashed_messages,
        "config": current_app.config,
    }
    env = current_app.jinja_env
    for name in ("lipsum", "cycler", "joiner", "namespace"):
        gfn = env.globals.get(name)
        if gfn is not None:
            rv[name] = gfn
    return rv


class MakoChallenge:
    engine: str = "mako"
    level_id: str = "0"
    title: str = ""
    description: str = ""

    def apply_waf(self, s: str) -> str:  # noqa: ARG002
        return s

    def build_template(self, raw: str) -> str:
        return self.apply_waf(raw)

    def render(self, template_after_waf: str, max_chars: int) -> RenderResult:
        try:
            tpl = Template(template_after_waf)
            out = plain_text_output(tpl.render(**_mako_render_kwargs()))
            truncated = len(out) > max_chars
            if truncated:
                out = out[:max_chars] + "\n... [输出已截断]"
            return RenderResult(
                practice_output=out,
                god_extra={"blind_hidden": None},
                error=None,
                exception_type=None,
                truncated=truncated,
            )
        except Exception as e:  # noqa: BLE001
            return RenderResult(
                practice_output="",
                god_extra={"blind_hidden": None},
                error=str(e),
                exception_type=type(e).__name__,
                truncated=False,
            )


class MakoLevel01(MakoChallenge):
    level_id = "0"
    title = "L1 - 无过滤"
    description = (
        "用户输入进入 Mako `Template(...).render()`。基础：`${7*7}`、`%for` / `%if`、"
        "`<% ... %>` 代码块、`<%! ... %>` 模块导入等。"
    )


class MakoLevel02(MakoChallenge):
    level_id = "1"
    title = "L2 - 拦截 `${`"
    description = "若包含 `${` 则整段替换为字面量 `WAF`。需用 `%` 代码块等其它语法面。"

    def apply_waf(self, s: str) -> str:
        return "WAF" if "${" in s else s


class MakoLevel03(MakoChallenge):
    level_id = "2"
    title = "L3 - 盲编译/渲染（correct / wrong）"
    description = (
        "仅尝试编译并渲染，成功返回 `correct`，失败返回 `wrong`；练习模式不回显求值结果。"
        "上帝模式可查看本应输出的文本。"
    )

    def render(self, template_after_waf: str, max_chars: int) -> RenderResult:
        try:
            tpl = Template(template_after_waf)
            hidden = plain_text_output(tpl.render(**_mako_render_kwargs()))
            truncated = len(hidden) > max_chars
            if truncated:
                hidden = hidden[:max_chars] + "\n... [输出已截断]"
            return RenderResult(
                practice_output="correct",
                god_extra={"blind_hidden": hidden},
                error=None,
                exception_type=None,
                truncated=truncated,
            )
        except Exception as e:  # noqa: BLE001
            return RenderResult(
                practice_output="wrong",
                god_extra={"blind_hidden": None},
                error=str(e),
                exception_type=type(e).__name__,
                truncated=False,
            )


class MakoLevel04(MakoChallenge):
    level_id = "3"
    title = "L4 - 禁止方括号"
    description = "包含 `[` 或 `]` 则返回 `WAF`。"

    def apply_waf(self, s: str) -> str:
        for i in ("[", "]"):
            if i in s:
                return "WAF"
        return s


class MakoLevel05(MakoChallenge):
    level_id = "4"
    title = "L5 - 禁止引号"
    description = "包含 `'` 或 `\"` 则返回 `WAF`。"

    def apply_waf(self, s: str) -> str:
        for i in ("'", '"'):
            if i in s:
                return "WAF"
        return s


class MakoLevel06(MakoChallenge):
    level_id = "5"
    title = "L6 - 禁止下划线"
    description = "包含 `_` 则返回 `WAF`。"

    def apply_waf(self, s: str) -> str:
        return "WAF" if "_" in s else s


class MakoLevel07(MakoChallenge):
    level_id = "6"
    title = "L7 - 禁止点号"
    description = "包含 `.` 则返回 `WAF`。"

    def apply_waf(self, s: str) -> str:
        return "WAF" if "." in s else s


class MakoLevel08(MakoChallenge):
    level_id = "7"
    title = "L8 - 关键字子串黑名单"
    description = (
        "命中子串（大小写敏感）：class, arg, form, value, data, request, init, global, "
        "open, mro, base, attr"
    )

    def apply_waf(self, s: str) -> str:
        bl = [
            "class",
            "arg",
            "form",
            "value",
            "data",
            "request",
            "init",
            "global",
            "open",
            "mro",
            "base",
            "attr",
        ]
        for i in bl:
            if i in s:
                return "WAF"
        return s


class MakoLevel09(MakoChallenge):
    level_id = "8"
    title = "L9 - 禁止数字"
    description = "包含 `0-9` 任一数字则返回 `WAF`。"

    def apply_waf(self, s: str) -> str:
        for d in "0123456789":
            if d in s:
                return "WAF"
        return s


class MakoLevel10(MakoChallenge):
    level_id = "9"
    title = "L10 - 前缀空分支"
    description = "在载荷前拼接 `% if False:\\n% endif\\n`，增加噪声并影响部分直写结构。"

    def apply_waf(self, s: str) -> str:
        return "% if False:\n% endif\n" + s


class MakoLevel11(MakoChallenge):
    level_id = "10"
    title = "L11 - 组合过滤"
    description = "禁止 `'\"+.request[]` 等。"

    def apply_waf(self, s: str) -> str:
        bl = ["'", '"', "+", "request", ".", "[", "]"]
        for i in bl:
            if i in s:
                return "WAF"
        return s


class MakoLevel12(MakoChallenge):
    level_id = "11"
    title = "L12 - 强字符集"
    description = "禁止 `_.'\"0123456789\\[]` 等。"

    def apply_waf(self, s: str) -> str:
        bl = ["_", ".", "0", "1", "2", "3", "4", "5", "6", "7", "8", "9", "\\", "'", '"', "[", "]"]
        for i in bl:
            if i in s:
                return "WAF"
        return s


class MakoLevel13(MakoChallenge):
    level_id = "12"
    title = "L13 - 扩展关键字与符号"
    description = "扩展黑名单：下划线、点号、反斜杠、引号、加号、request、class、init、arg、config、app、self、方括号等。"

    def apply_waf(self, s: str) -> str:
        bl = ["_", ".", "\\", "'", '"', "request", "+", "class", "init", "arg", "config", "app", "self", "[", "]"]
        for i in bl:
            if i in s:
                return "WAF"
        return s


ALL_MAKO_CHALLENGES: list[MakoChallenge] = [
    MakoLevel01(),
    MakoLevel02(),
    MakoLevel03(),
    MakoLevel04(),
    MakoLevel05(),
    MakoLevel06(),
    MakoLevel07(),
    MakoLevel08(),
    MakoLevel09(),
    MakoLevel10(),
    MakoLevel11(),
    MakoLevel12(),
    MakoLevel13(),
]
