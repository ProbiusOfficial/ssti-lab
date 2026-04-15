from __future__ import annotations

from typing import Any

from flask import render_template_string

from app.challenges.common import RenderResult, plain_text_output


class JinjaChallenge:
    engine: str = "jinja"
    level_id: str = "0"
    title: str = ""
    description: str = ""

    def apply_waf(self, s: str) -> str:  # noqa: ARG002
        return s

    def build_template(self, raw: str) -> str:
        return self.apply_waf(raw)

    def render(self, template_after_waf: str, max_chars: int) -> RenderResult:
        try:
            out = plain_text_output(render_template_string(template_after_waf))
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


class JinjaLevel01(JinjaChallenge):
    level_id = "0"
    title = "L1 - 无过滤"
    description = "用户输入原样进入 Jinja2 `render_template_string`。熟悉 `{{` 与 `{%` 语法。"


class JinjaLevel02(JinjaChallenge):
    level_id = "1"
    title = "L2 - 拦截 `{{`"
    description = "若包含 `{{` 则整段替换为字面量 `WAF`。需绕过双花括号检测。"

    def apply_waf(self, s: str) -> str:
        return "WAF" if "{{" in s else s


class JinjaLevel03(JinjaChallenge):
    level_id = "2"
    title = "L3 - 盲渲染（correct / wrong）"
    description = (
        "仅尝试渲染：成功返回 `correct`，失败返回 `wrong`；"
        "练习模式不回显求值结果。上帝模式可查看若成功则本应输出的内容。"
    )

    def render(self, template_after_waf: str, max_chars: int) -> RenderResult:
        try:
            hidden = plain_text_output(render_template_string(template_after_waf))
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


class JinjaLevel04(JinjaChallenge):
    level_id = "3"
    title = "L4 - 禁止方括号"
    description = "包含 `[` 或 `]` 则返回 `WAF`。"

    def apply_waf(self, s: str) -> str:
        bl = ["[", "]"]
        for i in bl:
            if i in s:
                return "WAF"
        return s


class JinjaLevel05(JinjaChallenge):
    level_id = "4"
    title = "L5 - 禁止引号"
    description = "包含 `'` 或 `\"` 则返回 `WAF`。"

    def apply_waf(self, s: str) -> str:
        bl = ["'", '"']
        for i in bl:
            if i in s:
                return "WAF"
        return s


class JinjaLevel06(JinjaChallenge):
    level_id = "5"
    title = "L6 - 禁止下划线"
    description = "包含 `_` 则返回 `WAF`。"

    def apply_waf(self, s: str) -> str:
        return "WAF" if "_" in s else s


class JinjaLevel07(JinjaChallenge):
    level_id = "6"
    title = "L7 - 禁止点号"
    description = "包含 `.` 则返回 `WAF`。"

    def apply_waf(self, s: str) -> str:
        return "WAF" if "." in s else s


class JinjaLevel08(JinjaChallenge):
    level_id = "7"
    title = "L8 - 关键字子串黑名单"
    description = (
        "命中任一子串即 `WAF`：class, arg, form, value, data, request, init, "
        "global, open, mro, base, attr"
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


class JinjaLevel09(JinjaChallenge):
    level_id = "8"
    title = "L9 - 禁止数字"
    description = "包含 `0-9` 任一数字则返回 `WAF`。"

    def apply_waf(self, s: str) -> str:
        for d in "0123456789":
            if d in s:
                return "WAF"
        return s


class JinjaLevel10(JinjaChallenge):
    level_id = "9"
    title = "L10 - 前缀置空 config / self"
    description = "在载荷前拼接 `{% set config=None%}{% set self=None%}`。"

    def apply_waf(self, s: str) -> str:
        return "{% set config=None%}{% set self=None%}" + s


class JinjaLevel11(JinjaChallenge):
    level_id = "10"
    title = "L11 - 组合过滤"
    description = "禁止 `'\"+.request[]` 等字符。"

    def apply_waf(self, s: str) -> str:
        bl = ["'", '"', "+", "request", ".", "[", "]"]
        for i in bl:
            if i in s:
                return "WAF"
        return s


class JinjaLevel12(JinjaChallenge):
    level_id = "11"
    title = "L12 - 强字符集"
    description = "禁止 `_.'\"0123456789\\[]` 等。"

    def apply_waf(self, s: str) -> str:
        bl = ["_", ".", "0", "1", "2", "3", "4", "5", "6", "7", "8", "9", "\\", "'", '"', "[", "]"]
        for i in bl:
            if i in s:
                return "WAF"
        return s


class JinjaLevel13(JinjaChallenge):
    level_id = "12"
    title = "L13 - 扩展关键字与符号"
    description = "扩展黑名单：`_ . \\ ' \" request + class init arg config app self []` 等。"

    def apply_waf(self, s: str) -> str:
        bl = [
            "_",
            ".",
            "\\",
            "'",
            '"',
            "request",
            "+",
            "class",
            "init",
            "arg",
            "config",
            "app",
            "self",
            "[",
            "]",
        ]
        for i in bl:
            if i in s:
                return "WAF"
        return s


ALL_JINJA_CHALLENGES: list[JinjaChallenge] = [
    JinjaLevel01(),
    JinjaLevel02(),
    JinjaLevel03(),
    JinjaLevel04(),
    JinjaLevel05(),
    JinjaLevel06(),
    JinjaLevel07(),
    JinjaLevel08(),
    JinjaLevel09(),
    JinjaLevel10(),
    JinjaLevel11(),
    JinjaLevel12(),
    JinjaLevel13(),
]
