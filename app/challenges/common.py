from __future__ import annotations

import html
from dataclasses import dataclass
from typing import Any


@dataclass
class RenderResult:
    """统一渲染结果，供路由组装 JSON。"""

    practice_output: str
    god_extra: dict[str, Any]
    error: str | None
    exception_type: str | None
    truncated: bool


def plain_text_output(value: object) -> str:
    """统一把渲染结果转为纯文本（抵消 Jinja autoescape 等带来的 HTML 实体）。"""
    if value is None:
        return ""
    return html.unescape(str(value))
