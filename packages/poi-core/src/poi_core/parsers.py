"""Parsers for the 7 Days to Die World files (prefabs.xml, zones.json, spawnpoints.xml)."""

import json
import xml.etree.ElementTree as ET
from pathlib import Path

from poi_core import PoiRecord


def parse_position(value: str) -> tuple[float, float, float]:
    x, y, z = (float(part) for part in value.split(","))
    return x, y, z


def parse_prefabs(world_dir: Path) -> list[PoiRecord]:
    root = ET.parse(world_dir / "prefabs.xml").getroot()
    records = []
    for el in root.findall("decoration"):
        x, y, z = parse_position(el.get("position", "0,0,0"))
        rotation = int(el.get("rotation", "0"))
        records.append(PoiRecord(el.get("name", "?"), "prefab", x, y, z, rotation))
    return records


def parse_zones(world_dir: Path) -> list[PoiRecord]:
    data = json.loads((world_dir / "zones.json").read_text(encoding="utf-8"))
    records = []
    for zone in data:
        if not zone.get("Active", True):
            continue
        corner1 = zone["Corner1"]
        corner2 = zone["Corner2"]
        x = (corner1["x"] + corner2["x"]) / 2
        y = (corner1["y"] + corner2["y"]) / 2
        z = (corner1["z"] + corner2["z"]) / 2
        records.append(PoiRecord(zone.get("Name", "?"), "city", x, y, z))
    return records


def parse_spawnpoints(world_dir: Path) -> list[PoiRecord]:
    root = ET.parse(world_dir / "spawnpoints.xml").getroot()
    records = []
    for el in root.findall("spawnpoint"):
        x, y, z = parse_position(el.get("position", "0,0,0"))
        records.append(PoiRecord("spawnpoint", "spawn", x, y, z))
    return records
