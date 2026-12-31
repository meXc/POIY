"""Tests for reading HeightMapSize from map_info.xml."""

from poi_core.world_map import read_heightmap_size


def test_fixture_heightmap_size(fixture_server):
    assert read_heightmap_size(fixture_server) == (10240.0, 10240.0)


def test_missing_file(tmp_path):
    (tmp_path / "World").mkdir()
    assert read_heightmap_size(tmp_path) is None


def test_malformed_xml(tmp_path):
    world = tmp_path / "World"
    world.mkdir()
    (world / "map_info.xml").write_text("<MapInfo><property", encoding="utf-8")
    assert read_heightmap_size(tmp_path) is None


def test_missing_property(tmp_path):
    world = tmp_path / "World"
    world.mkdir()
    (world / "map_info.xml").write_text(
        '<?xml version="1.0"?>\n<MapInfo>\n  <property name="Seed" value="1" />\n</MapInfo>',
        encoding="utf-8",
    )
    assert read_heightmap_size(tmp_path) is None


def test_non_numeric_value(tmp_path):
    world = tmp_path / "World"
    world.mkdir()
    (world / "map_info.xml").write_text(
        '<MapInfo><property name="HeightMapSize" value="big,10240" /></MapInfo>',
        encoding="utf-8",
    )
    assert read_heightmap_size(tmp_path) is None


def test_non_positive_value(tmp_path):
    world = tmp_path / "World"
    world.mkdir()
    (world / "map_info.xml").write_text(
        '<MapInfo><property name="HeightMapSize" value="10240,0" /></MapInfo>',
        encoding="utf-8",
    )
    assert read_heightmap_size(tmp_path) is None
