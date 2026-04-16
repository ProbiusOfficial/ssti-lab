from __future__ import annotations

from typing import Any, Iterable

from app.challenges.jinja_levels import ALL_JINJA_CHALLENGES
from app.challenges.mako_levels import ALL_MAKO_CHALLENGES
from app.challenges.tornado_levels import ALL_TORNADO_CHALLENGES

ENGINE_CHALLENGES: dict[str, list[Any]] = {
    "jinja": ALL_JINJA_CHALLENGES,
    "mako": ALL_MAKO_CHALLENGES,
    "tornado": ALL_TORNADO_CHALLENGES,
}


def _normalize_engine(engine: str) -> str:
    e = (engine or "jinja").lower().strip()
    return e if e in ENGINE_CHALLENGES else "jinja"


def iter_challenges(engine: str = "jinja") -> Iterable[Any]:
    return ENGINE_CHALLENGES[_normalize_engine(engine)]


def get_challenge(engine: str, level_id: str) -> Any:
    eng = _normalize_engine(engine)
    for c in ENGINE_CHALLENGES[eng]:
        if c.level_id == level_id:
            return c
    return ENGINE_CHALLENGES[eng][0]
