"""Helpers for copying self-contained test fixture data."""

import shutil
from pathlib import Path

WORLD_FILES = ("prefabs.xml", "zones.json", "spawnpoints.xml")


def copy_world_files(source_world: Path, dest_dir: Path) -> Path:
    """Copy the POI source files from a fixture world into dest_dir/World."""
    world = dest_dir / "World"
    world.mkdir(parents=True)
    for name in WORLD_FILES:
        shutil.copy2(source_world / name, world / name)
    return world
