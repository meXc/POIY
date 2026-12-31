"""Tests for the per-server index cache and error tolerance."""

import pytest

from poi_core.index import FileError, build_index, clear_cache
from helpers import copy_world_files


@pytest.fixture(autouse=True)
def _clean_cache():
    clear_cache()
    yield
    clear_cache()


def test_cache_reused(fixture_server, tmp_path):
    server = tmp_path / "SERVER"
    copy_world_files(fixture_server / "World", server)
    first = build_index(server)
    assert first.parsed_files == ("prefabs.xml", "zones.json", "spawnpoints.xml")
    assert first.cache_hits == ()
    second = build_index(server)
    assert second.cache_hits == ("prefabs.xml", "zones.json", "spawnpoints.xml")
    assert second.parsed_files == ()
    assert len(second.records) == len(first.records)


def test_cache_rebuilt_on_change(fixture_server, tmp_path):
    server = tmp_path / "SERVER"
    world = copy_world_files(fixture_server / "World", server)
    before = build_index(server)
    (world / "prefabs.xml").write_text(
        (world / "prefabs.xml")
        .read_text(encoding="utf-8")
        .replace(
            "</prefabs>",
            '<decoration type="model" name="new_poi" position="1,2,3" rotation="0" />\n</prefabs>',
        ),
        encoding="utf-8",
    )
    after = build_index(server)
    assert "prefabs.xml" in after.parsed_files
    assert "prefabs.xml" not in after.cache_hits
    names = {r.name for r in after.records}
    assert len(after.records) == len(before.records) + 1
    assert "new_poi" in names


def test_missing_prefabs_reported(fixture_server, tmp_path):
    server = tmp_path / "SERVER"
    world = copy_world_files(fixture_server / "World", server)
    (world / "prefabs.xml").unlink()
    index = build_index(server)
    assert FileError("prefabs.xml", "missing") in index.errors
    cities = [r for r in index.records if r.category == "city"]
    spawns = [r for r in index.records if r.category == "spawn"]
    assert cities and spawns
    assert not any(r.category == "prefab" for r in index.records)


def test_malformed_zones_reported(fixture_server, tmp_path):
    server = tmp_path / "SERVER"
    world = copy_world_files(fixture_server / "World", server)
    (world / "zones.json").write_text("not json at all", encoding="utf-8")
    index = build_index(server)
    assert FileError("zones.json", "malformed") in index.errors
    assert any(r.name == "army_camp_07" for r in index.records)
    spawns = [r for r in index.records if r.category == "spawn"]
    assert len(spawns) == 12


def test_index_on_fixture_server_matches_world_files(fixture_server):
    index = build_index(fixture_server)
    assert index.errors == ()
    counts = {
        c: sum(1 for r in index.records if r.category == c) for c in ("prefab", "city", "spawn")
    }
    assert counts["prefab"] > 5000
    assert counts["spawn"] == 12
