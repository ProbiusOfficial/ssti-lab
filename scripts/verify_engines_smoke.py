"""多引擎渲染冒烟：Tornado L1/L2/L3 与 L8（level id 7）。"""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app  # noqa: E402


def post(app, engine: str, level: str, template: str) -> dict:
    c = app.test_client()
    with app.test_request_context("/"):
        r = c.post(
            "/api/render",
            json={"engine": engine, "level": level, "mode": "god", "template": template},
        )
        return r.get_json() or {}


def main() -> None:
    app = create_app()
    with app.test_request_context("/"):
        d = post(app, "tornado", "0", "{{7*7}}")
        assert d.get("output") == "49", d

        d = post(app, "tornado", "1", "{{7*7}}")
        assert d.get("output") == "WAF", d

        d = post(app, "tornado", "2", "x")
        assert d.get("output") == "correct", d

        d = post(
            app,
            "tornado",
            "7",
            "{{__import__('subprocess').getoutput('echo L8')}}",
        )
        assert "L8" in d.get("output", ""), d

    print("verify_engines_smoke: tornado checks OK")


if __name__ == "__main__":
    main()
