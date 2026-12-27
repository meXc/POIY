"""World map metadata from a server save's World/map_info.xml."""

import xml.etree.ElementTree as ET
from pathlib import Path

WORLD_DIR = "World"
HEIGHTMAP_PROPERTY = "HeightMapSize"


def read_heightmap_size(server_dir: Path) -> tuple[float, float] | None:
    """(x, z) world size from HeightMapSize, None when missing/unusable.

    World coordinates run -x/2..+x/2 and -z/2..+z/2 with (0, 0) at the map center.
    """
    info = server_dir / WORLD_DIR / "map_info.xml"
    try:
        root = ET.parse(info).getroot()
    except (OSError, ET.ParseError):
        return None
    for prop in root.findall("property"):
        if prop.get("name") == HEIGHTMAP_PROPERTY:
            value = prop.get("value")
            if not value:
                return None
            parts = value.split(",")
            if len(parts) != 2:
                return None
            try:
                x, z = (float(part.strip()) for part in parts)
            except ValueError:
                return None
            if x <= 0 or z <= 0:
                return None
            return (x, z)
    return None
