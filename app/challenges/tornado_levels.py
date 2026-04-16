from __future__ import annotations

from types import SimpleNamespace
from typing import Any

from flask import has_request_context, request
from tornado.template import Template

from app.challenges.common import RenderResult, plain_text_output


def _tornado_generate_kwargs() -> dict[str, Any]:
    """与 `Template.generate()` 的 kwargs 合并语义一致；补充 Flask request 与 handler 桩。"""
    if not has_request_context():
        return {}

    def get_argument(name: str, default: Any = None) -> Any:
        return request.values.get(name, default)

    handler = SimpleNamespace(get_argument=get_argument)
    return {"request": request, "handler": handler}


class TornadoChallenge:
    engine: str = "tornado"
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
            raw_out = tpl.generate(**_tornado_generate_kwargs())
            out = plain_text_output(raw_out.decode("utf-8", errors="replace"))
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


class TornadoLevel01(TornadoChallenge):
    level_id = "0"
    title = "L1 - 无过滤"
    description = (
        "用户输入进入 Tornado `Template(...).generate()`（`bytes` 经 UTF-8 解码后回显）。"
        "熟悉 `{{ ... }}` 与 `{% ... %}`；默认命名空间含 `escape`（实为 `xhtml_escape`）、`datetime` 等。"
    )


class TornadoLevel02(TornadoChallenge):
    level_id = "1"
    title = "L2 - 拦截 `{{`"
    description = "若包含 `{{` 则整段替换为字面量 `WAF`。需用其它语法面或编码思路绕过双花括号检测。"

    def apply_waf(self, s: str) -> str:
        return "WAF" if "{{" in s else s


class TornadoLevel03(TornadoChallenge):
    level_id = "2"
    title = "L3 - 盲渲染（correct / wrong）"
    description = (
        "仅尝试编译并生成：成功返回 `correct`，失败返回 `wrong`；"
        "练习模式不回显求值结果。上帝模式可查看若成功则本应输出的内容。"
    )

    def render(self, template_after_waf: str, max_chars: int) -> RenderResult:
        try:
            tpl = Template(template_after_waf)
            raw_hidden = tpl.generate(**_tornado_generate_kwargs())
            hidden = plain_text_output(raw_hidden.decode("utf-8", errors="replace"))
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


class TornadoLevel04(TornadoChallenge):
    level_id = "3"
    title = "L4 - 禁止方括号"
    description = "包含 `[` 或 `]` 则返回 `WAF`。"

    def apply_waf(self, s: str) -> str:
        for i in ("[", "]"):
            if i in s:
                return "WAF"
        return s


class TornadoLevel05(TornadoChallenge):
    level_id = "4"
    title = "L5 - 禁止引号"
    description = "包含 `'` 或 `\"` 则返回 `WAF`。"

    def apply_waf(self, s: str) -> str:
        for i in ("'", '"'):
            if i in s:
                return "WAF"
        return s


class TornadoLevel06(TornadoChallenge):
    level_id = "5"
    title = "L6 - 禁止下划线"
    description = "包含 `_` 则返回 `WAF`。"

    def apply_waf(self, s: str) -> str:
        return "WAF" if "_" in s else s


class TornadoLevel07(TornadoChallenge):
    level_id = "6"
    title = "L7 - 禁止点号"
    description = "包含 `.` 则返回 `WAF`。"

    def apply_waf(self, s: str) -> str:
        return "WAF" if "." in s else s


class TornadoLevel08(TornadoChallenge):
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


class TornadoLevel09(TornadoChallenge):
    level_id = "8"
    title = "L9 - 禁止数字"
    description = "包含 `0-9` 任一数字则返回 `WAF`。"

    def apply_waf(self, s: str) -> str:
        for d in "0123456789":
            if d in s:
                return "WAF"
        return s


class TornadoLevel10(TornadoChallenge):
    level_id = "9"
    title = "L10 - 前缀置空 config / self"
    description = "在载荷前拼接 `{% set config=None %}{% set self=None %}`。"

    def apply_waf(self, s: str) -> str:
        return "{% set config=None %}{% set self=None %}" + s


class TornadoLevel11(TornadoChallenge):
    level_id = "10"
    title = "L11 - 组合过滤"
    description = "禁止 `'\"+.request[]` 等字符。"

    def apply_waf(self, s: str) -> str:
        bl = ["'", '"', "+", "request", ".", "[", "]"]
        for i in bl:
            if i in s:
                return "WAF"
        return s


class TornadoLevel12(TornadoChallenge):
    level_id = "11"
    title = "L12 - 强字符集"
    description = "禁止 `_.'\"0123456789\\[]` 等。"

    def apply_waf(self, s: str) -> str:
        bl = ["_", ".", "0", "1", "2", "3", "4", "5", "6", "7", "8", "9", "\\", "'", '"', "[", "]"]
        for i in bl:
            if i in s:
                return "WAF"
        return s


class TornadoLevel13(TornadoChallenge):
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


ALL_TORNADO_CHALLENGES: list[TornadoChallenge] = [
    TornadoLevel01(),
    TornadoLevel02(),
    TornadoLevel03(),
    TornadoLevel04(),
    TornadoLevel05(),
    TornadoLevel06(),
    TornadoLevel07(),
    TornadoLevel08(),
    TornadoLevel09(),
    TornadoLevel10(),
    TornadoLevel11(),
    TornadoLevel12(),
    TornadoLevel13(),
]
