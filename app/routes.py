from __future__ import annotations

import inspect
from typing import Any

from flask import Blueprint, jsonify, render_template, request

from app.challenges.registry import ENGINE_CHALLENGES, get_challenge, iter_challenges
from app.config import Config
from app.context import LabContext
from app.flagutil import write_flag_file

bp = Blueprint("main", __name__)


def _sanitize_mode(mode: str) -> str:
    return "god" if mode == "god" else "practice"


def _payload() -> dict[str, Any]:
    if request.is_json and request.get_json(silent=True):
        return dict(request.get_json(silent=True) or {})
    return dict(request.form or {})


def _preview_ctx() -> LabContext:
    q = request.args
    return LabContext(
        engine=str(q.get("engine", "jinja")),
        level=str(q.get("level", "0")),
        mode=_sanitize_mode(str(q.get("mode", "practice"))),
        template=str(q.get("template", "")),
    )


@bp.get("/")
def index():
    return render_template("index.html")


@bp.get("/api/engines")
def api_engines():
    titles = {"jinja": "Jinja2", "mako": "Mako", "tornado": "Tornado"}
    data = [{"id": k, "title": titles.get(k, k.title())} for k in ENGINE_CHALLENGES]
    return jsonify({"engines": data})


@bp.get("/api/levels")
def api_levels():
    engine = str(request.args.get("engine", "jinja"))
    data = [{"id": c.level_id, "title": c.title, "description": c.description} for c in iter_challenges(engine)]
    return jsonify({"engine": engine, "levels": data})


@bp.get("/api/template-preview")
def api_template_preview():
    ctx = _preview_ctx()
    ch = get_challenge(ctx.engine, ctx.level)
    built = ch.build_template(ctx.template)
    return jsonify(
        {
            "ok": True,
            "engine": ctx.engine,
            "level": ctx.level,
            "template_after_waf": built,
        }
    )


@bp.post("/api/render")
def api_render():
    body = _payload()
    ctx = LabContext.from_payload(body)
    ctx.mode = _sanitize_mode(ctx.mode)
    ch = get_challenge(ctx.engine, ctx.level)
    template_after_waf = ch.build_template(ctx.template)
    res = ch.render(template_after_waf, Config.SSTI_MAX_OUTPUT_CHARS)

    out = res.practice_output
    if res.error and ctx.mode == "practice" and ch.level_id != "2":
        out = f"[渲染异常] {res.exception_type or 'Error'}"

    if ctx.mode != "god":
        ok = res.error is None
        if ch.level_id == "2":
            ok = res.practice_output == "correct"
        return jsonify({"ok": ok, "output": out, "truncated": res.truncated})

    god_ok = res.error is None
    if ch.level_id == "2":
        god_ok = res.practice_output == "correct"
    god: dict[str, Any] = {
        "ok": god_ok,
        "output": res.practice_output,
        "truncated": res.truncated,
        "engine": ctx.engine,
        "level": ctx.level,
        "template_after_waf": template_after_waf,
        "error": res.error,
        "exception_type": res.exception_type,
        "source_class": type(ch).__name__,
    }
    if res.god_extra.get("blind_hidden") is not None:
        god["blind_would_output"] = res.god_extra["blind_hidden"]
    return jsonify(god)


@bp.get("/api/god/source")
def api_god_source():
    engine = str(request.args.get("engine", "jinja"))
    level = str(request.args.get("level", "0"))
    ch = get_challenge(engine, level)
    cls = type(ch)
    try:
        text = inspect.getsource(cls)
    except (TypeError, OSError) as e:
        return jsonify({"ok": False, "error": f"无法提取源码：{e}"}), 500
    mod = getattr(cls, "__module__", "")
    name = getattr(cls, "__name__", "Challenge")
    return jsonify({"ok": True, "path": f"{mod}.{name}", "source": text})


@bp.post("/api/admin/reset")
def api_admin_reset():
    token = request.headers.get("X-Reset-Token", "")
    if not Config.RESET_TOKEN:
        return jsonify({"ok": False, "error": "RESET_TOKEN 未配置，拒绝重置"}), 403
    if token != Config.RESET_TOKEN:
        return jsonify({"ok": False, "error": "令牌错误"}), 403
    try:
        write_flag_file(Config.FLAG_PATH)
    except OSError as e:
        return jsonify({"ok": False, "error": str(e)}), 500
    return jsonify({"ok": True, "message": "已重写 /flag（来自当前环境变量优先级）"})


@bp.get("/healthz")
def healthz():
    return jsonify({"ok": True})
