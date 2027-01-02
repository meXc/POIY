"""Tests for read-only prefab preview image lookup."""

from poi_core import paths
from poi_core.previews import clear_preview_cache, lookup_preview, resolve_preview


def test_exact_preview_found(tmp_path):
    pois = tmp_path / "Data" / "Prefabs" / "POIs"
    pois.mkdir(parents=True)
    image = pois / "factory_01.jpg"
    image.write_bytes(b"jpeg")

    assert lookup_preview("factory_01", tmp_path / "Data" / "Prefabs") == image


def test_case_insensitive_preview_found(tmp_path):
    pois = tmp_path / "Data" / "Prefabs" / "POIs"
    pois.mkdir(parents=True)
    image = pois / "Factory_01.JPG"
    image.write_bytes(b"jpeg")

    assert lookup_preview("factory_01", tmp_path / "Data" / "Prefabs") == image


def test_missing_file_or_directory_returns_none(tmp_path):
    prefabs = tmp_path / "Data" / "Prefabs"
    (prefabs / "POIs").mkdir(parents=True)
    assert lookup_preview("missing", prefabs) is None
    assert lookup_preview("factory_01", None) is None
    assert lookup_preview("", prefabs) is None
    assert lookup_preview("factory_01", tmp_path / "no_prefabs") is None


def test_resolve_preview_uses_localization_game_root(tmp_path):
    clear_preview_cache()
    game = tmp_path / "7 Days To Die"
    pois = game / "Data" / "Prefabs" / "POIs"
    pois.mkdir(parents=True)
    localization = game / "Data" / "Config" / "Localization.csv"
    localization.parent.mkdir(parents=True)
    localization.write_text("Key,english\nfoo,bar\n", encoding="utf-8")
    image = pois / "factory_01.jpg"
    image.write_bytes(b"jpeg")

    assert resolve_preview("factory_01", localization) == image


def test_lookup_is_read_only_and_refreshes_cache(tmp_path):
    clear_preview_cache()
    prefabs = tmp_path / "Data" / "Prefabs"
    pois = prefabs / "POIs"
    pois.mkdir(parents=True)
    before = {p.name for p in pois.iterdir()}

    assert lookup_preview("factory_01", prefabs) is None
    image = pois / "factory_01.jpg"
    image.write_bytes(b"jpeg")
    assert lookup_preview("factory_01", prefabs) == image
    assert {p.name for p in pois.iterdir()} == before | {"factory_01.jpg"}


def test_resolve_preview_uses_linux_snap_game_root(monkeypatch, tmp_path):
    clear_preview_cache()
    monkeypatch.setattr(paths.sys, "platform", "linux")
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.delenv("XDG_DATA_HOME", raising=False)
    pois = (
        tmp_path
        / "snap/steam/common/.local/share/Steam/steamapps/common/7 Days To Die"
        / "Data/Prefabs/POIs"
    )
    pois.mkdir(parents=True)
    image = pois / "Factory_01.JPG"
    image.write_bytes(b"jpeg")

    assert resolve_preview("factory_01") == image


def test_resolve_preview_falls_back_to_linux_xdg_game_root(monkeypatch, tmp_path):
    clear_preview_cache()
    monkeypatch.setattr(paths.sys, "platform", "linux")
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.delenv("XDG_DATA_HOME", raising=False)
    pois = tmp_path / ".local/share/Steam/steamapps/common/7 Days To Die/Data/Prefabs/POIs"
    pois.mkdir(parents=True)
    image = pois / "factory_01.jpg"
    image.write_bytes(b"jpeg")

    assert resolve_preview("factory_01") == image
