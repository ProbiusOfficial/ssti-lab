from __future__ import annotations

import os
from pathlib import Path


def resolve_flag_from_env() -> str:
    if os.environ.get("DASFLAG"):
        return str(os.environ.get("DASFLAG", ""))
    if os.environ.get("FLAG"):
        return str(os.environ.get("FLAG", ""))
    if os.environ.get("GZCTF_FLAG"):
        return str(os.environ.get("GZCTF_FLAG", ""))
    return str(os.environ.get("STATIC_FLAG", "HelloCTF{ssti_lab}"))


def write_flag_file(path: str | None = None) -> str:
    p = Path(path or os.environ.get("FLAG_PATH", "/flag"))
    flag = resolve_flag_from_env()
    p.write_text(flag, encoding="utf-8")
    try:
        p.chmod(0o644)
    except OSError:
        pass
    return flag
