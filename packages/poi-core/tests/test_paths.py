"""Tests for platform-aware default path candidates."""

from pathlib import Path

import pytest

from poi_core import paths


@pytest.fixture
def linux_platform(monkeypatch, tmp_path):
    monkeypatch.setattr(paths.sys, "platform", "linux")
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.delenv("XDG_DATA_HOME", raising=False)
    return tmp_path


def test_linux_saves_roots_order_without_xdg(linux_platform):
    home = linux_platform
    assert paths.linux_saves_roots() == [
        home / "snap/steam/common/.local/share/7DaysToDie/SavesLocal",
        home / ".local/share/7DaysToDie/SavesLocal",
        home / ".var/app/com.valvesoftware.Steam/data/7DaysToDie/SavesLocal",
    ]


def test_linux_saves_roots_respects_xdg_data_home(linux_platform, monkeypatch):
    xdg = linux_platform / "xdg-data"
    monkeypatch.setenv("XDG_DATA_HOME", str(xdg))
    assert paths.linux_saves_roots() == [
        linux_platform / "snap/steam/common/.local/share/7DaysToDie/SavesLocal",
        xdg / "7DaysToDie/SavesLocal",
        linux_platform / ".var/app/com.valvesoftware.Steam/data/7DaysToDie/SavesLocal",
    ]


def test_linux_game_dirs_order_without_xdg(linux_platform):
    home = linux_platform
    game = "7 Days To Die"
    assert paths.linux_game_dirs() == [
        home / f"snap/steam/common/.local/share/Steam/steamapps/common/{game}",
        home / f".local/share/Steam/steamapps/common/{game}",
        home / f".steam/steam/steamapps/common/{game}",
        home / f".var/app/com.valvesoftware.Steam/.local/share/Steam/steamapps/common/{game}",
    ]


def test_linux_game_dirs_respects_xdg_and_dedups(linux_platform, monkeypatch):
    xdg = linux_platform / "snap/steam/common/.local/share"
    monkeypatch.setenv("XDG_DATA_HOME", str(xdg))
    game = "7 Days To Die"
    assert paths.linux_game_dirs() == [
        xdg / f"Steam/steamapps/common/{game}",
        linux_platform / f".steam/steam/steamapps/common/{game}",
        linux_platform
        / f".var/app/com.valvesoftware.Steam/.local/share/Steam/steamapps/common/{game}",
    ]


def test_xdg_data_home_empty_or_relative_ignored(linux_platform, monkeypatch):
    for value in ("", "relative/data"):
        monkeypatch.setenv("XDG_DATA_HOME", value)
        assert linux_platform / ".local/share/7DaysToDie/SavesLocal" in paths.linux_saves_roots()
        assert (
            linux_platform / ".local/share/Steam/steamapps/common/7 Days To Die"
            in paths.linux_game_dirs()
        )


def test_windows_defaults_ignore_linux_candidates(monkeypatch, tmp_path):
    monkeypatch.setattr(paths.sys, "platform", "win32")
    monkeypatch.setenv("APPDATA", str(tmp_path / "appdata"))
    monkeypatch.setenv("ProgramFiles(x86)", str(tmp_path / "pf"))
    assert paths.default_saves_roots() == [tmp_path / "appdata/7DaysToDie/SavesLocal"]
    assert paths.default_game_dirs() == [tmp_path / "pf/Steam/steamapps/common/7 Days To Die"]
    assert paths.default_saves_roots()[0].is_dir() is False


def test_windows_defaults_without_env(monkeypatch):
    monkeypatch.setattr(paths.sys, "platform", "win32")
    monkeypatch.delenv("APPDATA", raising=False)
    monkeypatch.delenv("ProgramFiles(x86)", raising=False)
    assert paths.default_saves_roots() == []
    assert paths.default_game_dirs() == []


def test_first_existing_helpers(tmp_path):
    missing = tmp_path / "missing"
    first = tmp_path / "first"
    first.mkdir()
    second = tmp_path / "second"
    second.mkdir()
    assert paths.first_existing_dir([missing, first, second]) == first
    assert paths.first_existing_dir([missing]) is None

    file = first / "Localization.csv"
    file.write_text("x", encoding="utf-8")
    assert paths.first_existing_file([missing, file]) == file
    assert paths.first_existing_file([first]) is None
