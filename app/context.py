from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class LabContext:
    engine: str
    level: str
    mode: str
    template: str = ""

    @classmethod
    def from_payload(cls, data: dict[str, Any]) -> LabContext:
        return cls(
            engine=str(data.get("engine", "jinja")).lower().strip() or "jinja",
            level=str(data.get("level", "0")),
            mode=str(data.get("mode", "practice")),
            template="" if data.get("template") is None else str(data.get("template")),
        )
