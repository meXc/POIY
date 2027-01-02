"""Localization.csv lookup for in-game display names of POIs."""

import csv
import dataclasses
from dataclasses import dataclass
from pathlib import Path

from poi_core.paths import default_game_dirs, first_existing_file, is_linux

CONFIG_SUBPATH = Path("Data") / "Config" / "Localization.csv"


def default_localization_path() -> Path | None:
    """Default Localization.csv from platform Steam candidates, or None when unavailable."""
    candidates = [game_dir / CONFIG_SUBPATH for game_dir in default_game_dirs()]
    if is_linux():
        return first_existing_file(candidates)
    return candidates[0] if candidates else None


@dataclass(frozen=True)
class LocalizationMap:
    """Lowercased note -> localized display name, with parse diagnostics."""

    mapping: dict
    issues: tuple = ()
    from_cache: bool = False


_cache: dict[Path, tuple[tuple[int, int] | None, LocalizationMap]] = {}


def clear_localization_cache() -> None:
    _cache.clear()


def load_localization(path: Path) -> LocalizationMap:
    """Load (or reuse the cached) localization map for one CSV path."""
    path = Path(path)
    fingerprint = (path.stat().st_mtime_ns, path.stat().st_size) if path.is_file() else None
    cached = _cache.get(path)
    if cached is not None and cached[0] == fingerprint:
        return dataclasses.replace(cached[1], from_cache=True)
    result = _parse(path)
    _cache[path] = (fingerprint, result)
    return result


# Real 7D2D Localization.csv layout:
# Key,File,Type,UsedInMainMenu,NoTranslate,KeepLoaded,english,Context / Alternate Text,german,...
# Display name is column index 6.
KEY_COL = 0
ENGLISH_COL = 6


def _parse(path: Path) -> LocalizationMap:
    if not path.is_file():
        return LocalizationMap({}, ("missing",))
    try:
        with path.open(encoding="utf-8-sig", newline="") as handle:
            mapping: dict[str, str] = {}
            for row in csv.reader(handle):
                if len(row) <= ENGLISH_COL:
                    continue
                if (
                    row[KEY_COL].strip().lower() == "key"
                    and row[ENGLISH_COL].strip().lower() == "english"
                ):
                    continue  # header row
                key = row[KEY_COL].strip().lower()
                name = row[ENGLISH_COL].strip()
                if not key or not name:
                    continue
                mapping[key] = name
            if not mapping:
                return LocalizationMap({}, ("invalid: no usable rows",))
            return LocalizationMap(mapping)
    except (OSError, csv.Error):
        return LocalizationMap({}, ("unreadable",))
