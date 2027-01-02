"""Platform-aware default folder candidates for saves and game data."""

import os
from pathlib import Path
import sys

SNAP_DATA = Path("snap") / "steam" / "common" / ".local" / "share"
STEAM_COMMON = Path("Steam") / "steamapps" / "common"
GAME_FOLDER_NAME = "7 Days To Die"
SAVES_SUBPATH = Path("7DaysToDie") / "SavesLocal"
FLATPAK_STEAM = Path(".var") / "app" / "com.valvesoftware.Steam"


def is_linux() -> bool:
    """True on Linux (including snap/Flatpak Steam setups)."""
    return sys.platform.startswith("linux")


def _xdg_data_home() -> Path:
    """XDG data directory: $XDG_DATA_HOME when absolute, else ~/.local/share."""
    value = os.environ.get("XDG_DATA_HOME", "")
    fallback = Path.home() / ".local" / "share"
    if not value:
        return fallback
    candidate = Path(value).expanduser()
    return candidate if candidate.is_absolute() else fallback


def _dedup(paths: list[Path]) -> list[Path]:
    seen: set[Path] = set()
    out: list[Path] = []
    for path in paths:
        if path not in seen:
            seen.add(path)
            out.append(path)
    return out


def linux_saves_roots() -> list[Path]:
    """Ordered Linux saves-root candidates, snap Steam first."""
    home = Path.home()
    return _dedup(
        [
            home / SNAP_DATA / SAVES_SUBPATH,
            _xdg_data_home() / SAVES_SUBPATH,
            home / FLATPAK_STEAM / "data" / SAVES_SUBPATH,
        ]
    )


def linux_game_dirs() -> list[Path]:
    """Ordered Linux 7D2D install-root candidates, snap Steam first."""
    home = Path.home()
    return _dedup(
        [
            home / SNAP_DATA / STEAM_COMMON / GAME_FOLDER_NAME,
            _xdg_data_home() / STEAM_COMMON / GAME_FOLDER_NAME,
            home / ".steam" / "steam" / "steamapps" / "common" / GAME_FOLDER_NAME,
            home / FLATPAK_STEAM / ".local" / "share" / STEAM_COMMON / GAME_FOLDER_NAME,
        ]
    )


def default_saves_roots() -> list[Path]:
    """Platform-specific saves-root candidates."""
    if is_linux():
        return linux_saves_roots()
    appdata = os.environ.get("APPDATA")
    return [Path(appdata) / "7DaysToDie" / "SavesLocal"] if appdata else []


def default_game_dirs() -> list[Path]:
    """Platform-specific 7D2D install-root candidates."""
    if is_linux():
        return linux_game_dirs()
    base = os.environ.get("ProgramFiles(x86)")
    return [Path(base) / STEAM_COMMON / GAME_FOLDER_NAME] if base else []


def first_existing_dir(candidates: list[Path]) -> Path | None:
    """First candidate that is an existing directory."""
    for candidate in candidates:
        if candidate.is_dir():
            return candidate
    return None


def first_existing_file(candidates: list[Path]) -> Path | None:
    """First candidate that is an existing file."""
    for candidate in candidates:
        if candidate.is_file():
            return candidate
    return None
