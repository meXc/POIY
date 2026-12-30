"""Case-insensitive POI filtering shared by the GUI and tests."""

from typing import Iterable

from poi_core import CATEGORY_PREFAB, PoiRecord


def filter_records(
    records: Iterable[PoiRecord],
    query: str,
    categories: Iterable[str],
    localization: dict[str, str] | None = None,
    allowed_prefabs: set[str] | None = None,
) -> list[PoiRecord]:
    """Records whose raw or localized name contains query, optionally limited by block-bearing prefabs."""
    needle = query.strip().lower()
    active = set(categories)
    allowed_lower = (
        {name.lower() for name in allowed_prefabs} if allowed_prefabs is not None else None
    )
    matches = []
    for r in records:
        if r.category not in active:
            continue
        if allowed_lower is not None:
            if r.category != CATEGORY_PREFAB:
                continue
            if r.name not in allowed_prefabs and r.name.lower() not in allowed_lower:
                continue
        localized = localization.get(r.name.lower()) if localization else None
        if needle in r.name.lower() or (localized and needle in localized.lower()):
            matches.append(r)
    return matches


def display_name(
    record: PoiRecord,
    localization: dict[str, str] | None = None,
) -> str:
    """Localized display name when present, raw name otherwise."""
    if localization:
        localized = localization.get(record.name.lower())
        if localized:
            return localized
    return record.name
