"""Server save folder discovery and labeling."""

import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path

from poi_core.paths import default_saves_roots, first_existing_dir

WORLD_DIR = "World"
POI_FILES = ("prefabs.xml", "zones.json", "spawnpoints.xml")


@dataclass(frozen=True)
class ServerInfo:
    """A discovered server save folder with its display labels."""

    path: Path
    folder_name: str
    address: str | None
    world_label: str

    @property
    def display_label(self) -> str:
        addr = self.address if self.address else "unknown address"
        return f"{self.world_label} @ {addr}"


def is_server_dir(path: Path) -> bool:
    """True when the folder has a World subfolder with at least one POI file."""
    world = path / WORLD_DIR
    if not world.is_dir():
        return False
    return any((world / name).is_file() for name in POI_FILES)


def read_address(server_dir: Path) -> str | None:
    """First non-empty line of hosts.txt, or None when missing/unreadable."""
    hosts = server_dir / "hosts.txt"
    try:
        text = hosts.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None
    for line in text.splitlines():
        line = line.strip()
        if line:
            return line
    return None


def read_world_label(server_dir: Path) -> str:
    """worldName (gameName) from RemoteWorldInfo.xml, falling back to one part, folder name."""
    info = server_dir / "RemoteWorldInfo.xml"
    try:
        root = ET.parse(info).getroot()
        world = (root.get("worldName") or "").strip()
        game = (root.get("gameName") or "").strip()
        if world and game:
            return f"{world} ({game})"
        if world:
            return world
        if game:
            return game
    except (OSError, ET.ParseError):
        pass
    return server_dir.name


def scan_servers(root: Path) -> list[ServerInfo]:
    """List valid server save folders directly under the saves root."""
    if not root.is_dir():
        return []
    servers = []
    for entry in sorted(root.iterdir()):
        if entry.is_dir() and is_server_dir(entry):
            servers.append(
                ServerInfo(
                    path=entry,
                    folder_name=entry.name,
                    address=read_address(entry),
                    world_label=read_world_label(entry),
                )
            )
    return servers


def default_root() -> Path | None:
    """Platform default saves root: first existing Linux candidate, else Windows APPDATA path."""
    candidates = default_saves_roots()
    return first_existing_dir(candidates) or (candidates[0] if candidates else None)
