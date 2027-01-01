"""Read-only lookup of prefab preview images in the 7D2D game data folder."""

from __future__ import annotations

from pathlib import Path

from poi_core.blocks import default_prefabs_dir

POIS_DIR_NAME = "POIs"
PREVIEW_SUFFIX = ".jpg"

_index_cache: dict[Path, tuple[tuple[int, int] | None, dict[str, Path]]] = {}


def clear_preview_cache() -> None:
    """Forget cached directory listings (also useful for tests)."""
    _index_cache.clear()


def _pois_dir_fingerprint(path: Path) -> tuple[int, int] | None:
    try:
        stat = path.stat()
    except OSError:
        return None
    return (stat.st_mtime_ns, stat.st_size)


def _stem_index(pois_dir: Path) -> dict[str, Path]:
    fingerprint = _pois_dir_fingerprint(pois_dir)
    cached = _index_cache.get(pois_dir)
    if cached is not None and cached[0] == fingerprint:
        return cached[1]
    index: dict[str, Path] = {}
    try:
        for entry in pois_dir.iterdir():
            if entry.is_file() and entry.suffix.lower() == PREVIEW_SUFFIX:
                index.setdefault(entry.stem.lower(), entry)
    except OSError:
        index = {}
    _index_cache[pois_dir] = (fingerprint, index)
    return index


def lookup_preview(prefab_name: str, prefabs_dir: Path | None) -> Path | None:
    """Return the `.jpg` preview path for a prefab, or None when missing.

    `prefabs_dir` is the game's `Data/Prefabs` folder; previews live in its
    `POIs` subfolder. Filenames are matched case-insensitively.
    """
    if not prefabs_dir or not prefab_name:
        return None
    pois_dir = Path(prefabs_dir) / POIS_DIR_NAME
    direct = pois_dir / f"{prefab_name}{PREVIEW_SUFFIX}"
    if direct.is_file():
        return direct
    return _stem_index(pois_dir).get(str(prefab_name).lower())


def resolve_preview(prefab_name: str, localization_path: Path | None = None) -> Path | None:
    """Look up a prefab preview using the resolved game install path."""
    return lookup_preview(prefab_name, default_prefabs_dir(localization_path))
