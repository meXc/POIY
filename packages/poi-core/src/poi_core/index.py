"""Per-server POI index with a file-fingerprint cache."""

import json
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path

from poi_core import PoiRecord
from poi_core.discovery import WORLD_DIR
from poi_core.parsers import parse_prefabs, parse_spawnpoints, parse_zones

SOURCE_FILES = ("prefabs.xml", "zones.json", "spawnpoints.xml")
PARSERS = {
    "prefabs.xml": parse_prefabs,
    "zones.json": parse_zones,
    "spawnpoints.xml": parse_spawnpoints,
}


def file_fingerprint(world_dir: Path, name: str) -> tuple[int, int] | None:
    """(mtime_ns, size) of a source file, None when missing."""
    path = world_dir / name
    if not path.is_file():
        return None
    stat = path.stat()
    return (stat.st_mtime_ns, stat.st_size)


@dataclass(frozen=True)
class FileError:
    file: str
    reason: str


@dataclass(frozen=True)
class ServerIndex:
    """POI records for one server plus parse diagnostics."""

    server_dir: Path
    records: tuple[PoiRecord, ...]
    errors: tuple[FileError, ...]
    parsed_files: tuple[str, ...]
    cache_hits: tuple[str, ...]


_cache: dict[Path, dict[str, tuple[tuple[int, int], tuple[PoiRecord, ...]]]] = {}


def clear_cache() -> None:
    _cache.clear()


def build_index(server_dir: Path) -> ServerIndex:
    """Build (or reuse the cached) POI index for one server folder."""
    world_dir = server_dir / WORLD_DIR
    entries = _cache.setdefault(server_dir, {})
    records: list[PoiRecord] = []
    errors: list[FileError] = []
    parsed: list[str] = []
    hits: list[str] = []
    for name in SOURCE_FILES:
        fingerprint = file_fingerprint(world_dir, name)
        if fingerprint is None:
            errors.append(FileError(name, "missing"))
            continue
        cached = entries.get(name)
        if cached is not None and cached[0] == fingerprint:
            records.extend(cached[1])
            hits.append(name)
            continue
        try:
            file_records = PARSERS[name](world_dir)
        except (json.JSONDecodeError, ET.ParseError):
            errors.append(FileError(name, "malformed"))
            continue
        except OSError:
            errors.append(FileError(name, "unreadable"))
            continue
        entries[name] = (fingerprint, tuple(file_records))
        records.extend(file_records)
        parsed.append(name)
    records.sort(key=lambda r: (r.name, r.category))
    return ServerIndex(
        server_dir=server_dir,
        records=tuple(records),
        errors=tuple(errors),
        parsed_files=tuple(parsed),
        cache_hits=tuple(hits),
    )
