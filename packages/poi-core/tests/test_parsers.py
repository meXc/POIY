"""Tests for prefabs/zones/spawnpoints parsing on the example fixture."""

import shutil
from pathlib import Path

from poi_core.parsers import parse_prefabs, parse_spawnpoints, parse_zones

FIXTURE_ROOT = Path(__file__).resolve().parents[3] / "example" / "SavesLocal"
FIXTURE_WORLD = FIXTURE_ROOT / "91E3E5D969F86844BDFB8BFC950A350E" / "World"


def test_prefab_count_matches_file():
    raw = (FIXTURE_WORLD / "prefabs.xml").read_text(encoding="utf-8")
    expected = raw.count("<decoration")
    records = parse_prefabs(FIXTURE_WORLD)
    assert len(records) == expected
    assert all(r.category == "prefab" for r in records)


def test_army_camp_07_spot_check():
    records = parse_prefabs(FIXTURE_WORLD)
    match = [r for r in records if r.name == "army_camp_07"]
    # Prefab names can repeat in a world; the spec scenario requires a record
    # at the fixture position (3177, 31, 3648).
    assert (3177.0, 31.0, 3648.0) in [(r.x, r.y, r.z) for r in match]
    assert all(r.category == "prefab" for r in match)


def test_city_names_and_midpoints():
    records = parse_zones(FIXTURE_WORLD)
    by_name = {r.name: r for r in records}
    assert by_name["Rostock"].category == "city"
    assert (by_name["Rostock"].x, by_name["Rostock"].y, by_name["Rostock"].z) == (
        1773.5,
        0.0,
        4364.5,
    )
    assert (by_name["Hamburg"].x, by_name["Hamburg"].y, by_name["Hamburg"].z) == (
        -754.0,
        0.0,
        3997.5,
    )


def test_zone_corners_stored():
    records = parse_zones(FIXTURE_WORLD)
    rostock = next(r for r in records if r.name == "Rostock")
    assert rostock.corner1 == (1404, 0, 4707)
    assert rostock.corner2 == (2143, 0, 4022)


def test_prefab_and_spawn_have_no_corners():
    prefabs = parse_prefabs(FIXTURE_WORLD)
    spawns = parse_spawnpoints(FIXTURE_WORLD)
    assert all(r.corner1 is None and r.corner2 is None for r in prefabs)
    assert all(r.corner1 is None and r.corner2 is None for r in spawns)


def test_records_with_corners_stay_hashable():
    records = parse_zones(FIXTURE_WORLD)
    checked = set(records)
    assert len(checked) == len(records)
    checked.discard(records[0])
    assert records[0] not in checked


def test_inactive_zone_skipped(tmp_path):
    zones = tmp_path / "zones.json"
    zones.write_text(
        '[{"Active":true,"Name":"On","Corner1":{"x":0,"y":0,"z":0},'
        '"Corner2":{"x":10,"y":0,"z":10}},'
        '{"Active":false,"Name":"Off","Corner1":{"x":0,"y":0,"z":0},'
        '"Corner2":{"x":10,"y":0,"z":10}}]',
        encoding="utf-8",
    )
    records = parse_zones(tmp_path)
    assert [r.name for r in records] == ["On"]


def test_spawnpoints():
    records = parse_spawnpoints(FIXTURE_WORLD)
    assert len(records) == 12
    assert all(r.category == "spawn" and r.name == "spawnpoint" for r in records)
    first = records[0]
    assert (first.x, first.y, first.z) == (-2865.0, 47.7317, -2265.0)


def copy_world_files(dest_dir: Path) -> Path:
    world = dest_dir / "World"
    world.mkdir(parents=True)
    for name in ("prefabs.xml", "zones.json", "spawnpoints.xml"):
        shutil.copy2(FIXTURE_WORLD / name, world / name)
    return world
