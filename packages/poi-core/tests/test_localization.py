"""Tests for Localization.csv parsing, default path, and cache behavior."""

from pathlib import Path

import pytest

from poi_core import paths
from poi_core.localization import (
    clear_localization_cache,
    default_localization_path,
    load_localization,
)

CSV_FIXTURE = (
    "Key,File,Type,UsedInMainMenu,NoTranslate,KeepLoaded,english,german\n"
    "army_camp_07,POI,POIName,,x,x,Army Camp,Militärlager\n"
    '"desert ruin, big",POI,POIName,,x,x,Big Desert Ruin,Wüste Ruine\n'
    "no_name,POI,POIName,,x,x,,\n"
    "hamburg,POI,POIName,,x,x,Hamburg,Hamburg\n"
)


@pytest.fixture(autouse=True)
def _clean_cache():
    clear_localization_cache()
    yield
    clear_localization_cache()


def _write_csv(tmp_path: Path) -> Path:
    csv_path = tmp_path / "Localization.csv"
    csv_path.write_text(CSV_FIXTURE, encoding="utf-8")
    return csv_path


def test_default_path_found(tmp_path, monkeypatch):
    monkeypatch.setattr(paths.sys, "platform", "win32")
    monkeypatch.setenv("ProgramFiles(x86)", str(tmp_path))
    steam_default = (
        tmp_path / "Steam" / "steamapps" / "common" / "7 Days To Die" / "Data" / "Config"
    )
    steam_default.mkdir(parents=True)
    csv_path = steam_default / "Localization.csv"
    csv_path.write_text(CSV_FIXTURE, encoding="utf-8")
    resolved = default_localization_path()
    assert resolved == csv_path
    assert resolved.is_file()


def test_default_path_missing_env(monkeypatch):
    monkeypatch.setattr(paths.sys, "platform", "win32")
    monkeypatch.delenv("ProgramFiles(x86)", raising=False)
    assert default_localization_path() is None


def test_default_path_env_set_but_file_absent(tmp_path, monkeypatch):
    monkeypatch.setattr(paths.sys, "platform", "win32")
    monkeypatch.setenv("ProgramFiles(x86)", str(tmp_path))
    resolved = default_localization_path()
    assert resolved is not None
    assert not resolved.is_file()


def test_load_mapping_quoted_and_skips_empty(tmp_path):
    result = load_localization(_write_csv(tmp_path))
    assert result.mapping["army_camp_07"] == "Army Camp"
    assert result.mapping["desert ruin, big"] == "Big Desert Ruin"
    assert "no_name" not in result.mapping
    assert result.issues == ()


def test_header_row_is_skipped(tmp_path):
    csv_path = tmp_path / "Localization.csv"
    csv_path.write_text(
        "Key,File,Type,UsedInMainMenu,NoTranslate,KeepLoaded,english\n"
        "army_camp_07,POI,POIName,,x,x,Army Camp\n",
        encoding="utf-8",
    )
    result = load_localization(csv_path)
    assert result.mapping["army_camp_07"] == "Army Camp"
    assert "key" not in result.mapping


def test_extract_without_header_parses(tmp_path):
    csv_path = tmp_path / "Localization.csv"
    csv_path.write_text(
        "abandoned_house_02,POI,POIName,,x,x,Jack & Sally's Getaway,,,,,\n", encoding="utf-8"
    )
    result = load_localization(csv_path)
    assert result.mapping["abandoned_house_02"] == "Jack & Sally's Getaway"


def test_no_usable_rows_is_invalid(tmp_path):
    csv_path = tmp_path / "Localization.csv"
    csv_path.write_text("english,server\nx,y\nshort,row\n", encoding="utf-8")
    result = load_localization(csv_path)
    assert result.mapping == {}
    assert any("invalid" in issue for issue in result.issues)


def test_missing_file_reports_issue(tmp_path):
    result = load_localization(tmp_path / "nope.csv")
    assert result.mapping == {}
    assert result.issues == ("missing",)


def test_cache_reused_when_unchanged(tmp_path):
    csv_path = _write_csv(tmp_path)
    first = load_localization(csv_path)
    second = load_localization(csv_path)
    assert not first.from_cache
    assert second.from_cache
    assert second.mapping == first.mapping


def test_cache_refreshed_on_modification(tmp_path):
    csv_path = _write_csv(tmp_path)
    load_localization(csv_path)
    csv_path.write_text(CSV_FIXTURE + "ruin_ruins,POI,POIName,,x,x,Ruins,Ruine\n", encoding="utf-8")
    refreshed = load_localization(csv_path)
    assert not refreshed.from_cache
    assert refreshed.mapping["ruin_ruins"] == "Ruins"


def _linux_csv(tmp_path, game_dir: Path) -> Path:
    csv_path = game_dir / "Data" / "Config" / "Localization.csv"
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    csv_path.write_text(CSV_FIXTURE, encoding="utf-8")
    return csv_path


def test_linux_default_path_prefers_snap_steam(monkeypatch, tmp_path):
    monkeypatch.setattr(paths.sys, "platform", "linux")
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.delenv("XDG_DATA_HOME", raising=False)
    snap = _linux_csv(
        tmp_path,
        tmp_path / "snap/steam/common/.local/share/Steam/steamapps/common/7 Days To Die",
    )
    xdg = _linux_csv(tmp_path, tmp_path / ".local/share/Steam/steamapps/common/7 Days To Die")
    assert default_localization_path() == snap
    snap.unlink()
    assert default_localization_path() == xdg


def test_linux_default_path_respects_xdg_data_home(monkeypatch, tmp_path):
    monkeypatch.setattr(paths.sys, "platform", "linux")
    monkeypatch.setenv("HOME", str(tmp_path))
    xdg = tmp_path / "xdg-data"
    monkeypatch.setenv("XDG_DATA_HOME", str(xdg))
    csv_path = _linux_csv(tmp_path, xdg / "Steam/steamapps/common/7 Days To Die")
    assert default_localization_path() == csv_path


def test_linux_default_path_missing_returns_none(monkeypatch, tmp_path):
    monkeypatch.setattr(paths.sys, "platform", "linux")
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.delenv("XDG_DATA_HOME", raising=False)
    assert default_localization_path() is None
