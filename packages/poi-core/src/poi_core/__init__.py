"""Core library for discovering, parsing and indexing 7 Days to Die saves."""

from dataclasses import dataclass

CATEGORY_PREFAB = "prefab"
CATEGORY_CITY = "city"
CATEGORY_SPAWN = "spawn"
CATEGORIES = (CATEGORY_PREFAB, CATEGORY_CITY, CATEGORY_SPAWN)


@dataclass(frozen=True)
class PoiRecord:
    """A searchable point of interest parsed from a server save."""

    name: str
    category: str
    x: float
    y: float
    z: float
    rotation: int = 0
    corner1: tuple[float, float, float] | None = None
    corner2: tuple[float, float, float] | None = None
