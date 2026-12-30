"""Tests for server discovery using the example fixture."""

from pathlib import Path

from poi_core.discovery import default_root, read_address, read_world_label, scan_servers

FIXTURE_ROOT = Path(__file__).resolve().parents[3] / "example" / "SavesLocal"


def test_scan_finds_fixture_server():
    servers = scan_servers(FIXTURE_ROOT)
    assert [s.folder_name for s in servers] == ["91E3E5D969F86844BDFB8BFC950A350E"]


def test_full_label_from_hosts_and_remote_world_info():
    server = scan_servers(FIXTURE_ROOT)[0]
    assert server.address == "157.90.181.56:26928"
    assert server.world_label == "spielundspass (2026_06_29)"
    assert server.display_label == "spielundspass (2026_06_29) @ 157.90.181.56:26928"


def test_non_save_folder_ignored(tmp_path):
    junk = tmp_path / "junk"
    junk.mkdir()
    (tmp_path / "not-a-server").mkdir()
    (tmp_path / "not-a-server" / "World").mkdir()
    (tmp_path / "not-a-server" / "World" / "biomes.png").write_text("x")
    junk.joinpath("World").mkdir()
    junk.joinpath("World", "prefabs.xml").write_text("<prefabs/>")
    servers = scan_servers(tmp_path)
    assert [s.folder_name for s in servers] == ["junk"]


def test_missing_root_returns_empty(tmp_path):
    assert scan_servers(tmp_path / "does-not-exist") == []
    assert scan_servers(tmp_path) == []


def test_missing_hosts_falls_back_to_folder_name(tmp_path):
    server = tmp_path / "SAVEFOLDER"
    world = server / "World"
    world.mkdir(parents=True)
    (world / "prefabs.xml").write_text("<prefabs/>")
    (server / "RemoteWorldInfo.xml").write_text('<RemoteWorldInfo gameName="worldy" />')
    info = scan_servers(tmp_path)[0]
    assert info.address is None
    assert info.display_label == "worldy @ unknown address"


def test_worldname_only_label(tmp_path):
    server = tmp_path / "SAVEWORLD"
    world = server / "World"
    world.mkdir(parents=True)
    (world / "prefabs.xml").write_text("<prefabs/>")
    (server / "hosts.txt").write_text("10.0.0.1:26927\n")
    (server / "RemoteWorldInfo.xml").write_text(
        '<RemoteWorldInfo worldName="myworld" gameVersion="V.3.50.16" />'
    )
    info = scan_servers(tmp_path)[0]
    assert info.world_label == "myworld"
    assert info.display_label == "myworld @ 10.0.0.1:26927"


def test_gamename_only_no_empty_parentheses(tmp_path):
    server = tmp_path / "SAVEGAME"
    world = server / "World"
    world.mkdir(parents=True)
    (world / "prefabs.xml").write_text("<prefabs/>")
    (server / "hosts.txt").write_text("10.0.0.2:26927\n")
    (server / "RemoteWorldInfo.xml").write_text(
        '<RemoteWorldInfo gameName="2026_06_29" gameVersion="V.3.50.16" />'
    )
    info = scan_servers(tmp_path)[0]
    assert info.world_label == "2026_06_29"
    assert info.display_label == "2026_06_29 @ 10.0.0.2:26927"


def test_no_name_attributes_falls_back_to_folder_name(tmp_path):
    server = tmp_path / "SAVEFALLBACK"
    world = server / "World"
    world.mkdir(parents=True)
    (world / "prefabs.xml").write_text("<prefabs/>")
    (server / "hosts.txt").write_text("10.0.0.3:26927\n")
    (server / "RemoteWorldInfo.xml").write_text('<RemoteWorldInfo gameVersion="V.3.50.16" />')
    info = scan_servers(tmp_path)[0]
    assert info.world_label == "SAVEFALLBACK"


def test_malformed_remote_world_info_falls_back_to_folder_name(tmp_path):
    server = tmp_path / "SAVEFOLDER2"
    world = server / "World"
    world.mkdir(parents=True)
    (world / "spawnpoints.xml").write_text("<spawnpoints/>")
    (server / "hosts.txt").write_text("127.0.0.1:26926\n")
    (server / "RemoteWorldInfo.xml").write_text("<RemoteWorldInfo gameName=\nbroken")
    info = scan_servers(tmp_path)[0]
    assert info.world_label == "SAVEFOLDER2"
    assert info.address == "127.0.0.1:26926"


def test_default_root_resolves_to_appdata(monkeypatch, tmp_path):
    monkeypatch.setenv("APPDATA", str(tmp_path))
    assert default_root() == tmp_path / "7DaysToDie" / "SavesLocal"
