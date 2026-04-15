"""粗测 Mako 前几关渲染（不依赖宿主机是否存在 /flag）。"""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app  # noqa: E402


def post(app, level: str, template: str) -> dict:
    c = app.test_client()
    with app.test_request_context("/"):
        r = c.post("/api/render", json={"engine": "mako", "level": level, "mode": "god", "template": template})
        return r.get_json() or {}


def main() -> None:
    app = create_app()
    with app.test_request_context("/"):
        d = post(app, "0", "${7*7}")
        assert d.get("output") == "49", d

        d = post(
            app,
            "1",
            "<%!\nimport os\n%>\n<%\ncontext.write('ok')\n%>",
        )
        assert "ok" in d.get("output", ""), d

        d = post(app, "2", "x")
        assert d.get("output") == "correct", d

        d = post(app, "3", "${7*7}")
        assert d.get("output") == "49", d

        d = post(app, "7", "${__import__('subprocess').getoutput('echo L8')}")
        assert "L8" in d.get("output", ""), d

    print("verify_mako_levels: basic checks OK")


if __name__ == "__main__":
    main()
