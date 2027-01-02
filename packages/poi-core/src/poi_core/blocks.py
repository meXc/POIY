"""Incremental cache of target block names found in prefab .blocks.nim files."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
import json
import os
from pathlib import Path
import struct
import tempfile
from typing import Iterator, Sequence
import xml.etree.ElementTree as ET

from poi_core.paths import default_game_dirs, first_existing_dir, is_linux

DEFAULT_BLOCKS_GLOB = "*.blocks.nim"
BLOCK_SUFFIX = ".blocks.nim"
BLOCK_ID_MASK = 0x7FF  # 11-bit mask (2047)
HEADER_STRUCT = struct.Struct("<II")  # u32 unknown_version, u32 block_count
BLOCK_PREFIX_STRUCT = struct.Struct("<IB")  # u32 raw_block_id, u8 name_length
META_VERSION = 3

TARGET_BLOCKS: tuple[str, ...] = (
    "cntVendingMachine",
    "cntVendingMachineTrader",
    "cntVendingMachine2",
    "cntVendingMachineEnergy",
    "cntVendingMachineWater",
    "cntVendingMachineSnacksFull",
)

CACHE_DIR_NAME = "POIFinder"
CACHE_FILE_NAME = "block_cache.json"
GAME_SUBPATH = Path("Steam") / "steamapps" / "common" / "7 Days To Die"


@dataclass(frozen=True)
class DecodedBlock:
    index: int
    offset: int
    raw_block_id: int
    block_id: int
    name_length: int
    name: str


def default_cache_dir() -> Path:
    """App-owned cache folder under user AppData (fallback home dotfolder)."""
    appdata = os.environ.get("APPDATA")
    if appdata:
        return Path(appdata) / CACHE_DIR_NAME
    return Path.home() / ".poi_finder"


def default_block_cache_path() -> Path:
    return default_cache_dir() / CACHE_FILE_NAME


def default_game_dir(localization_path: Path | None = None) -> Path | None:
    """Locate the 7D2D game root from a selected Localization.csv or platform default."""
    if localization_path is not None:
        candidate = Path(localization_path).parent.parent.parent
        if (candidate / "Data").is_dir():
            return candidate
    candidates = default_game_dirs()
    if is_linux():
        candidates = [candidate for candidate in candidates if (candidate / "Data").is_dir()]
    return first_existing_dir(candidates)


def default_prefabs_dir(localization_path: Path | None = None) -> Path | None:
    """Locate Data/Prefabs from a selected Localization.csv or the default Steam install."""
    game_dir = default_game_dir(localization_path)
    if game_dir is not None:
        candidate = game_dir / "Data" / "Prefabs"
        if candidate.is_dir():
            return candidate
    return None


def default_blockplaceholders_path(localization_path: Path | None = None) -> Path | None:
    """Locate Data/Config/blockplaceholders.xml from the resolved game root."""
    game_dir = default_game_dir(localization_path)
    if game_dir is not None:
        candidate = game_dir / "Data" / "Config" / "blockplaceholders.xml"
        if candidate.is_file():
            return candidate
    return None


def _read_exact(file_obj, size: int, context: str) -> bytes:
    chunk = file_obj.read(size)
    if len(chunk) != size:
        raise ValueError(f"Truncated {context}: expected {size} bytes, got {len(chunk)}")
    return chunk


def iter_blocks_nim(
    path: str | Path,
    *,
    encoding: str = "utf-8",
    endian: str = "<",
) -> Iterator[DecodedBlock]:
    """Lazily yield DecodedBlock records from a .blocks.nim file."""
    header_struct = struct.Struct(f"{endian}II")
    prefix_struct = struct.Struct(f"{endian}IB")

    with Path(path).open("rb") as f:
        header_bytes = _read_exact(f, header_struct.size, "header")
        _, block_count = header_struct.unpack(header_bytes)

        for idx in range(block_count):
            record_offset = f.tell()
            prefix_bytes = _read_exact(f, prefix_struct.size, f"block {idx} prefix")
            raw_block_id, name_length = prefix_struct.unpack(prefix_bytes)

            name_bytes = _read_exact(f, name_length, f"block {idx} name")
            name = name_bytes.decode(encoding)

            yield DecodedBlock(
                index=idx,
                offset=record_offset,
                raw_block_id=raw_block_id,
                block_id=raw_block_id & BLOCK_ID_MASK,
                name_length=name_length,
                name=name,
            )


def _default_sidecar_path(output_json: Path) -> Path:
    return output_json.with_name(f"{output_json.name}.meta.json")


def _load_json_dict(path: Path) -> dict:
    if not path.is_file():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, json.JSONDecodeError, UnicodeDecodeError):
        return {}


def load_block_cache(path: str | Path) -> dict[str, dict[str, float] | list[str]]:
    """Read a block_name cache. Supports v3 {file: chance} and legacy v2 [file]."""
    data = _load_json_dict(Path(path))
    out: dict[str, dict[str, float] | list[str]] = {}
    for name, value in data.items():
        if isinstance(value, dict):
            parsed: dict[str, float] = {}
            for label, chance in value.items():
                try:
                    parsed[str(label)] = float(chance)
                except (TypeError, ValueError):
                    continue
            out[str(name)] = parsed
        elif isinstance(value, list):
            out[str(name)] = [str(label) for label in value]
    return out


def _write_json_atomic(path: Path, payload: dict) -> None:
    """Atomically write JSON to path using a same-directory temp file and os.replace."""
    path.parent.mkdir(parents=True, exist_ok=True)
    serialized = json.dumps(payload, indent=2) + "\n"

    tmp_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=path.parent,
            prefix=f".{path.name}.",
            suffix=".tmp",
            delete=False,
        ) as tmp_file:
            tmp_path = Path(tmp_file.name)
            tmp_file.write(serialized)
            tmp_file.flush()
            os.fsync(tmp_file.fileno())

        os.replace(tmp_path, path)
        tmp_path = None
    finally:
        if tmp_path is not None:
            try:
                tmp_path.unlink(missing_ok=True)
            except OSError:
                pass


def _parse_prob(value: str | None) -> float:
    if value is None or value == "":
        return 1.0
    try:
        prob = float(value)
    except (TypeError, ValueError):
        return 1.0
    return prob if prob > 0 else 0.0


def load_placeholder_targets(
    path: str | Path | None,
    targets: Sequence[str],
) -> dict[str, dict[str, float]]:
    """Return placeholder_name -> {target_block: chance_percent} for VendingEnabled=true.

    Options with sandboxoption="!VendingEnabled" are ignored for matching and totals.
    Missing prob defaults to 1. Chance is target_prob / total_enabled_prob * 100.
    Missing/malformed files return an empty mapping.
    """
    if path is None:
        return {}
    xml_path = Path(path)
    if not xml_path.is_file():
        return {}
    try:
        root = ET.parse(xml_path).getroot()
    except (OSError, ET.ParseError):
        return {}

    target_set = set(targets)

    def _enabled_blocks(placeholder) -> list[tuple[str, float]]:
        enabled: list[tuple[str, float]] = []
        for block in placeholder.findall("block"):
            block_name = block.get("name")
            if not block_name or block.get("sandboxoption") == "!VendingEnabled":
                continue
            prob = _parse_prob(block.get("prob"))
            if prob <= 0:
                continue
            enabled.append((block_name, prob))
        return enabled

    direct: dict[str, dict[str, float]] = {}
    for placeholder in root.findall("placeholder"):
        name = placeholder.get("name")
        if not name:
            continue
        enabled = _enabled_blocks(placeholder)
        total = sum(prob for _, prob in enabled)
        if total <= 0:
            continue
        chances: dict[str, float] = {}
        for block_name, prob in enabled:
            if block_name in target_set:
                chances[block_name] = chances.get(block_name, 0.0) + (prob / total * 100.0)
        if chances:
            direct[name] = chances

    # bounded resolution for placeholder->placeholder indirection
    resolved: dict[str, dict[str, float]] = dict(direct)
    for placeholder in root.findall("placeholder"):
        name = placeholder.get("name")
        if not name or name in resolved:
            continue
        enabled = _enabled_blocks(placeholder)
        total = sum(prob for _, prob in enabled)
        if total <= 0:
            continue
        chances: dict[str, float] = {}
        for block_name, prob in enabled:
            if block_name in target_set:
                chances[block_name] = chances.get(block_name, 0.0) + (prob / total * 100.0)
            elif block_name in direct:
                for target, target_chance in direct[block_name].items():
                    chances[target] = chances.get(target, 0.0) + (prob / total * target_chance)
        if chances:
            resolved[name] = chances
    return resolved


def _placeholder_fingerprint(path: Path | None) -> dict | None:
    if path is None or not Path(path).is_file():
        return None
    try:
        stat = Path(path).stat()
    except OSError:
        return None
    return {
        "path": Path(path).name,
        "size": stat.st_size,
        "mtime_ns": stat.st_mtime_ns,
    }


def _merge_match(matches: dict[str, float], target: str, chance: float) -> None:
    prev = matches.get(target)
    if prev is None or chance > prev:
        matches[target] = chance


def _matches_for_names(
    names: set[str], targets: set[str], placeholder_map: dict[str, dict[str, float]]
) -> dict[str, float]:
    matches: dict[str, float] = {}
    for name in names:
        if name in targets:
            _merge_match(matches, name, 100.0)
        mapped = placeholder_map.get(name)
        if mapped:
            for target, chance in mapped.items():
                if target in targets:
                    _merge_match(matches, target, chance)
    return matches


def _normalize_meta_matches(raw) -> dict[str, float]:
    if isinstance(raw, dict):
        out: dict[str, float] = {}
        for name, chance in raw.items():
            try:
                out[str(name)] = float(chance)
            except (TypeError, ValueError):
                continue
        return out
    if isinstance(raw, list):
        # legacy v2 sidecar: names only => treat as 100% direct
        return {str(name): 100.0 for name in raw}
    return {}


def write_block_cache_json(
    folder: str | Path,
    output_json: str | Path,
    block_names: Sequence[str],
    *,
    pattern: str = DEFAULT_BLOCKS_GLOB,
    recursive: bool = False,
    relative_paths: bool = True,
    encoding: str = "utf-8",
    endian: str = "<",
    sidecar_path: str | Path | None = None,
    placeholder_path: str | Path | None = None,
) -> Path:
    """Incrementally scan .blocks.nim files and atomically write a target -> {file: chance} cache."""
    root = Path(folder)
    out_path = Path(output_json)
    meta_path = Path(sidecar_path) if sidecar_path is not None else _default_sidecar_path(out_path)

    targets = set(block_names)
    sorted_targets = sorted(targets)
    ph_path = Path(placeholder_path) if placeholder_path is not None else None
    ph_fp = _placeholder_fingerprint(ph_path)
    placeholder_map = load_placeholder_targets(ph_path, sorted_targets)

    prev_cache = _load_json_dict(out_path)
    prev_meta = _load_json_dict(meta_path)

    targets_match = (
        prev_meta.get("version") == META_VERSION
        and prev_meta.get("targets") == sorted_targets
        and prev_meta.get("placeholder") == ph_fp
    )
    prev_files_meta: dict[str, dict] = (
        prev_meta.get("files", {})
        if targets_match and isinstance(prev_meta.get("files"), dict)
        else {}
    )

    file_to_matches: dict[str, dict[str, float]] = defaultdict(dict)
    if targets_match:
        for name, paths in prev_cache.items():
            if isinstance(paths, dict):
                for label, chance in paths.items():
                    if label in prev_files_meta:
                        try:
                            _merge_match(file_to_matches[label], str(name), float(chance))
                        except (TypeError, ValueError):
                            pass
            elif isinstance(paths, list):
                for label in paths:
                    if label in prev_files_meta:
                        _merge_match(file_to_matches[label], str(name), 100.0)

    candidates = [
        p for p in (root.rglob(pattern) if recursive else root.glob(pattern)) if p.is_file()
    ]
    candidates.sort()

    new_files_meta: dict[str, dict] = {}

    for file_path in candidates:
        label = file_path.relative_to(root).as_posix() if relative_paths else file_path.name
        try:
            stat = file_path.stat()
        except OSError:
            continue
        size = stat.st_size
        mtime_ns = stat.st_mtime_ns

        prior = prev_files_meta.get(label)
        if prior is not None and prior.get("size") == size and prior.get("mtime_ns") == mtime_ns:
            prior_matches = _normalize_meta_matches(
                prior.get("matches", prior.get("matched_names"))
            )
            new_files_meta[label] = {
                "size": size,
                "mtime_ns": mtime_ns,
                "matches": prior_matches,
            }
            for name, chance in prior_matches.items():
                _merge_match(file_to_matches[label], name, chance)
            continue

        # Changed or new file: drop stale entries and rescan.
        file_to_matches.pop(label, None)

        matched: dict[str, float] = {}
        try:
            names_in_file: set[str] = set()
            for block in iter_blocks_nim(file_path, encoding=encoding, endian=endian):
                names_in_file.add(block.name)
            matched = _matches_for_names(names_in_file, targets, placeholder_map)
            for name, chance in matched.items():
                _merge_match(file_to_matches[label], name, chance)
        except (ValueError, UnicodeDecodeError, OSError, struct.error):
            matched = {}
            file_to_matches.pop(label, None)

        new_files_meta[label] = {
            "size": size,
            "mtime_ns": mtime_ns,
            "matches": matched,
        }

    # Build the cache strictly from current candidates so removed files drop out.
    cache_by_name: dict[str, dict[str, float]] = defaultdict(dict)
    for label, meta in new_files_meta.items():
        for name, chance in _normalize_meta_matches(meta.get("matches")).items():
            prev = cache_by_name[name].get(label)
            if prev is None or chance > prev:
                cache_by_name[name][label] = chance

    cache = {
        name: {p: cache_by_name[name][p] for p in sorted(cache_by_name[name])}
        for name in sorted(cache_by_name)
    }
    sidecar = {
        "version": META_VERSION,
        "targets": sorted_targets,
        "placeholder": ph_fp,
        "files": new_files_meta,
    }

    _write_json_atomic(out_path, cache)
    _write_json_atomic(meta_path, sidecar)
    return out_path


def build_block_cache(
    prefabs_dir: Path | None,
    *,
    output_json: Path | None = None,
    block_names: Sequence[str] = TARGET_BLOCKS,
    localization_path: Path | None = None,
    placeholder_path: Path | None = None,
) -> dict[str, dict[str, float] | list[str]]:
    """Refresh the AppData cache for prefabs_dir and return the loaded cache."""
    out = output_json if output_json is not None else default_block_cache_path()
    if prefabs_dir is None or not Path(prefabs_dir).is_dir():
        return {}
    ph = (
        Path(placeholder_path)
        if placeholder_path is not None
        else default_blockplaceholders_path(localization_path)
    )
    write_block_cache_json(
        folder=prefabs_dir,
        output_json=out,
        block_names=block_names,
        recursive=True,
        relative_paths=True,
        placeholder_path=ph,
    )
    return load_block_cache(out)


def _basename_no_blocks_suffix(label: str) -> str | None:
    basename = str(label).replace("\\", "/").rsplit("/", 1)[-1]
    if basename.endswith(BLOCK_SUFFIX):
        return basename[: -len(BLOCK_SUFFIX)]
    return None


def prefab_stems_for_block(
    cache: dict[str, dict[str, float] | list[str]], block_name: str
) -> set[str]:
    """Prefab names (file stems) listed under block_name in a block cache."""
    value = cache.get(block_name, {})
    stems: set[str] = set()
    labels = value.keys() if isinstance(value, dict) else value if isinstance(value, list) else []
    for label in labels:
        stem = _basename_no_blocks_suffix(str(label))
        if stem:
            stems.add(stem)
    return stems


def prefab_chances_for_block(
    cache: dict[str, dict[str, float] | list[str]], block_name: str
) -> dict[str, float]:
    """Prefab name (lowercased) -> spawn chance percent for block_name."""
    value = cache.get(block_name, {})
    out: dict[str, float] = {}
    if isinstance(value, dict):
        for label, chance in value.items():
            stem = _basename_no_blocks_suffix(str(label))
            if not stem:
                continue
            try:
                pct = float(chance)
            except (TypeError, ValueError):
                continue
            key = stem.lower()
            if key not in out or pct > out[key]:
                out[key] = pct
    elif isinstance(value, list):
        for label in value:
            stem = _basename_no_blocks_suffix(str(label))
            if stem:
                out.setdefault(stem.lower(), 100.0)
    return out
