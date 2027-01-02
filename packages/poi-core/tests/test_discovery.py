"""Tests for server discovery using the test fixtures."""

from poi_core import paths
from poi_core.discovery import default_root, read_address, read_world_label, scan_servers


def test_scan_finds_fixture_server(fixture_saves_root):
    servers = scan_servers(fixture_saves_root)
    assert [s.folder_name for s in servers] == ["91E3E5D969F86844BDFB8BFC950A350E"]


def test_full_label_from_hosts_and_remote_world_info(fixture_saves_root):
    server = scan_servers(fixture_saves_root)[0]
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
    monkeypatch.setattr(paths.sys, "platform", "win32")
    monkeypatch.setenv("APPDATA", str(tmp_path))
    assert default_root() == tmp_path / "7DaysToDie" / "SavesLocal"


def _linux_home(monkeypatch, tmp_path):
    monkeypatch.setattr(paths.sys, "platform", "linux")
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.delenv("XDG_DATA_HOME", raising=False)
    return tmp_path


def test_linux_default_root_prefers_snap_steam(monkeypatch, tmp_path):
    home = _linux_home(monkeypatch, tmp_path)
    snap = home / "snap/steam/common/.local/share/7DaysToDie/SavesLocal"
    xdg = home / ".local/share/7DaysToDie/SavesLocal"
    snap.mkdir(parents=True)
    xdg.mkdir(parents=True)
    assert default_root() == snap


def test_linux_default_root_falls_back_to_xdg(monkeypatch, tmp_path):
    home = _linux_home(monkeypatch, tmp_path)
    xdg = home / ".local/share/7DaysToDie/SavesLocal"
    xdg.mkdir(parents=True)
    assert default_root() == xdg


def test_linux_default_root_respects_xdg_data_home(monkeypatch, tmp_path):
    home = _linux_home(monkeypatch, tmp_path)
    custom = tmp_path / "custom-data"
    xdg = custom / "7DaysToDie/SavesLocal"
    xdg.mkdir(parents=True)
    monkeypatch.setenv("XDG_DATA_HOME", str(custom))
    assert default_root() == xdg


def test_linux_default_root_falls_back_to_flatpak(monkeypatch, tmp_path):
    home = _linux_home(monkeypatch, tmp_path)
    flatpak = home / ".var/app/com.valvesoftware.Steam/data/7DaysToDie/SavesLocal"
    flatpak.mkdir(parents=True)
    assert default_root() == flatpak


def test_linux_default_root_fallback_when_no_candidate_exists(monkeypatch, tmp_path):
    home = _linux_home(monkeypatch, tmp_path)
    assert default_root() == home / "snap/steam/common/.local/share/7DaysToDie/SavesLocal"
    assert scan_servers(default_root()) == []


def test_linux_default_root_ignores_wine_appdata(monkeypatch, tmp_path):
    home = _linux_home(monkeypatch, tmp_path)
    monkeypatch.setenv("APPDATA", str(tmp_path / "wine-appdata"))
    snap = home / "snap/steam/common/.local/share/7DaysToDie/SavesLocal"
    snap.mkdir(parents=True)
    assert default_root() == snap


def test_explicit_root_overrides_linux_discovery(monkeypatch, tmp_path, fixture_saves_root):
    home = _linux_home(monkeypatch, tmp_path)
    snap = home / "snap/steam/common/.local/share/7DaysToDie/SavesLocal"
    snap.mkdir(parents=True)
    assert default_root() == snap
    assert [s.folder_name for s in scan_servers(fixture_saves_root)] == [
        "91E3E5D969F86844BDFB8BFC950A350E"
    ]
