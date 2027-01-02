"""Tests for .blocks.nim decoding and the incremental AppData block cache."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from poi_core import blocks, paths
from poi_core.blocks import (
    BLOCK_PREFIX_STRUCT,
    HEADER_STRUCT,
    META_VERSION,
    TARGET_BLOCKS,
    build_block_cache,
    default_block_cache_path,
    default_cache_dir,
    default_prefabs_dir,
    iter_blocks_nim,
    load_block_cache,
    prefab_stems_for_block,
    write_block_cache_json,
)


def make_blocks_nim(path: Path, names: list[str], *, raw_ids: list[int] | None = None) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = bytearray(HEADER_STRUCT.pack(1, len(names)))
    for i, name in enumerate(names):
        raw_id = raw_ids[i] if raw_ids else 22461 + i
        encoded = name.encode("utf-8")
        payload.extend(BLOCK_PREFIX_STRUCT.pack(raw_id, len(encoded)))
        payload.extend(encoded)
    path.write_bytes(payload)
    return path


def test_iter_blocks_nim_decodes_records_and_rejects_truncation(tmp_path):
    path = make_blocks_nim(
        tmp_path / "shop.blocks.nim",
        ["air", "cntVendingMachine2", "woodShapes:pole"],
        raw_ids=[0, 23053, 316],
    )
    decoded = list(iter_blocks_nim(path))
    assert [d.name for d in decoded] == ["air", "cntVendingMachine2", "woodShapes:pole"]
    assert [d.raw_block_id for d in decoded] == [0, 23053, 316]
    assert [d.block_id for d in decoded] == [0, 23053 & blocks.BLOCK_ID_MASK, 316]
    assert decoded[1].index == 1
    assert decoded[1].offset == HEADER_STRUCT.size + 5 + 3
    assert decoded[1].name_length == len("cntVendingMachine2")

    truncated = tmp_path / "truncated.blocks.nim"
    truncated.write_bytes(path.read_bytes()[:-4])
    with pytest.raises(ValueError, match="Truncated"):
        list(iter_blocks_nim(truncated))
    truncated.write_bytes(path.read_bytes()[:3])
    with pytest.raises(ValueError, match="Truncated header"):
        list(iter_blocks_nim(truncated))


def test_prefab_stems_for_block_exact_and_nested(tmp_path, monkeypatch):
    cache = {
        "cntVendingMachine2": ["POIs/shop_01.blocks.nim", "Parts/part_01.blocks.nim"],
        "cntVendingMachineTrader": ["POIs/trader_bob.blocks.nim"],
    }
    assert prefab_stems_for_block(cache, "cntVendingMachine2") == {"shop_01", "part_01"}
    assert prefab_stems_for_block(cache, "cntVendingMachineTrader") == {"trader_bob"}
    assert prefab_stems_for_block(cache, "cntVendingMachine2Broken") == set()
    assert prefab_stems_for_block({}, "cntVendingMachine2") == set()


def test_write_cache_indexes_exact_targets_only(tmp_path, monkeypatch):
    monkeypatch.setenv("APPDATA", str(tmp_path / "appdata"))
    prefabs = tmp_path / "game" / "Data" / "Prefabs"
    make_blocks_nim(
        prefabs / "POIs" / "shop_01.blocks.nim",
        [
            "cntVendingMachine2",
            "cntVendingMachine2Broken",
            "cntVendingMachine2RandomLootHelper",
            "cntVendingMachineSnacksRandomLootHelper",
        ],
    )
    make_blocks_nim(prefabs / "Parts" / "part_01.blocks.nim", ["cntVendingMachineTrader"])
    make_blocks_nim(prefabs / "POIs" / "helper_only.blocks.nim", ["cntVendingMachineEnergyBroken"])

    out = default_block_cache_path()
    write_block_cache_json(prefabs, out, TARGET_BLOCKS, recursive=True)
    cache = load_block_cache(out)
    assert cache == {
        "cntVendingMachine2": {"POIs/shop_01.blocks.nim": 100.0},
        "cntVendingMachineTrader": {"Parts/part_01.blocks.nim": 100.0},
    }
    assert prefab_stems_for_block(cache, "cntVendingMachine2") == {"shop_01"}
    assert prefab_stems_for_block(cache, "cntVendingMachineSnacksFull") == set()

    sidecar = json.loads((out.with_name(f"{out.name}.meta.json")).read_text(encoding="utf-8"))
    assert sidecar["version"] == META_VERSION
    assert sidecar["targets"] == sorted(TARGET_BLOCKS)
    assert set(sidecar["files"]) == {
        "POIs/shop_01.blocks.nim",
        "Parts/part_01.blocks.nim",
        "POIs/helper_only.blocks.nim",
    }
    assert sidecar["files"]["POIs/shop_01.blocks.nim"]["matches"] == {"cntVendingMachine2": 100.0}
    assert sidecar["files"]["POIs/helper_only.blocks.nim"]["matches"] == {}
    assert default_cache_dir() == tmp_path / "appdata" / "POIFinder"
    assert list(default_cache_dir().glob("*.tmp")) == []


def test_incremental_cache_reuse_change_and_removal(tmp_path, monkeypatch):
    prefabs = tmp_path / "Prefabs"
    first = make_blocks_nim(prefabs / "POIs" / "a.blocks.nim", ["cntVendingMachine2"])
    second = make_blocks_nim(prefabs / "POIs" / "b.blocks.nim", ["cntVendingMachineEnergy"])
    out = tmp_path / "appdata" / "block_cache.json"

    read_paths: list[str] = []
    real_iter = blocks.iter_blocks_nim

    def spy(path, **kwargs):
        read_paths.append(Path(path).name)
        return real_iter(path, **kwargs)

    monkeypatch.setattr(blocks, "iter_blocks_nim", spy)

    write_block_cache_json(prefabs, out, TARGET_BLOCKS, recursive=True)
    assert sorted(read_paths) == ["a.blocks.nim", "b.blocks.nim"]
    read_paths.clear()

    write_block_cache_json(prefabs, out, TARGET_BLOCKS, recursive=True)
    assert read_paths == []
    assert load_block_cache(out)["cntVendingMachine2"] == {"POIs/a.blocks.nim": 100.0}

    # Adding a target to a changes only that file; stale matches are replaced.
    make_blocks_nim(first, ["cntVendingMachineWater"])
    write_block_cache_json(prefabs, out, TARGET_BLOCKS, recursive=True)
    assert read_paths == ["a.blocks.nim"]
    cache = load_block_cache(out)
    assert "cntVendingMachine2" not in cache
    assert cache["cntVendingMachineWater"] == {"POIs/a.blocks.nim": 100.0}
    assert cache["cntVendingMachineEnergy"] == {"POIs/b.blocks.nim": 100.0}
    read_paths.clear()

    # Removing a file drops its entries from both cache and sidecar.
    second.unlink()
    write_block_cache_json(prefabs, out, TARGET_BLOCKS, recursive=True)
    assert read_paths == []
    cache = load_block_cache(out)
    assert cache == {"cntVendingMachineWater": {"POIs/a.blocks.nim": 100.0}}
    sidecar = json.loads((out.with_name(f"{out.name}.meta.json")).read_text(encoding="utf-8"))
    assert "POIs/b.blocks.nim" not in sidecar["files"]


def test_cache_rebuilds_on_target_or_version_change(tmp_path, monkeypatch):
    prefabs = tmp_path / "Prefabs"
    make_blocks_nim(prefabs / "a.blocks.nim", ["cntVendingMachine2"])
    out = tmp_path / "appdata" / "block_cache.json"

    reads: list[str] = []
    real_iter = blocks.iter_blocks_nim

    def spy(path, **kwargs):
        reads.append(Path(path).name)
        return real_iter(path, **kwargs)

    monkeypatch.setattr(blocks, "iter_blocks_nim", spy)

    write_block_cache_json(prefabs, out, TARGET_BLOCKS, recursive=True)
    assert reads == ["a.blocks.nim"]
    reads.clear()

    write_block_cache_json(prefabs, out, ("cntVendingMachine2",), recursive=True)
    assert reads == ["a.blocks.nim"]
    sidecar = json.loads((out.with_name(f"{out.name}.meta.json")).read_text(encoding="utf-8"))
    assert sidecar["targets"] == ["cntVendingMachine2"]
    reads.clear()

    monkeypatch.setattr(blocks, "META_VERSION", META_VERSION + 1)
    write_block_cache_json(prefabs, out, ("cntVendingMachine2",), recursive=True)
    assert reads == ["a.blocks.nim"]


def test_corrupt_cache_and_sidecar_are_rebuilt(tmp_path):
    prefabs = tmp_path / "Prefabs"
    make_blocks_nim(prefabs / "a.blocks.nim", ["cntVendingMachineTrader"])
    out = tmp_path / "appdata" / "block_cache.json"
    out.parent.mkdir(parents=True)
    meta = out.with_name(f"{out.name}.meta.json")
    out.write_text("{broken json", encoding="utf-8")
    meta.write_text("not json", encoding="utf-8")
    assert load_block_cache(out) == {}

    write_block_cache_json(prefabs, out, TARGET_BLOCKS, recursive=True)
    assert load_block_cache(out) == {"cntVendingMachineTrader": {"a.blocks.nim": 100.0}}


def test_prefab_source_resolution_and_read_only_saves(tmp_path, monkeypatch):
    monkeypatch.setattr(paths.sys, "platform", "win32")
    monkeypatch.setenv("APPDATA", str(tmp_path / "appdata"))
    monkeypatch.setenv("ProgramFiles(x86)", str(tmp_path / "programfiles"))
    default_prefabs = tmp_path / "programfiles" / blocks.GAME_SUBPATH / "Data" / "Prefabs"
    selected_prefabs = tmp_path / "custom" / "Data" / "Prefabs"
    localization = tmp_path / "custom" / "Data" / "Config" / "Localization.csv"

    assert default_prefabs_dir(localization) is None
    assert default_prefabs_dir() is None
    assert build_block_cache(None) == {}
    assert not default_block_cache_path().exists()

    default_prefabs.mkdir(parents=True)
    make_blocks_nim(default_prefabs / "POIs" / "default_poi.blocks.nim", ["cntVendingMachine"])
    assert default_prefabs_dir(localization) == default_prefabs
    assert default_prefabs_dir() == default_prefabs

    make_blocks_nim(selected_prefabs / "POIs" / "custom_poi.blocks.nim", ["cntVendingMachine"])
    assert default_prefabs_dir(localization) == selected_prefabs

    saves_root = tmp_path / "saves" / "server" / "World"
    saves_root.mkdir(parents=True)
    before = {p.name for p in saves_root.iterdir()}

    cache = build_block_cache(selected_prefabs)
    assert cache == {"cntVendingMachine": {"POIs/custom_poi.blocks.nim": 100.0}}
    assert default_block_cache_path().is_file()
    assert default_block_cache_path().with_name("block_cache.json.meta.json").is_file()
    assert {p.name for p in saves_root.iterdir()} == before


def test_truncated_block_file_is_skipped(tmp_path):
    prefabs = tmp_path / "Prefabs"
    make_blocks_nim(prefabs / "POIs" / "good.blocks.nim", ["cntVendingMachineWater"])
    bad = prefabs / "POIs" / "bad.blocks.nim"
    bad.write_bytes((prefabs / "POIs" / "good.blocks.nim").read_bytes()[:-3])
    out = tmp_path / "appdata" / "block_cache.json"

    write_block_cache_json(prefabs, out, TARGET_BLOCKS, recursive=True)
    assert load_block_cache(out) == {"cntVendingMachineWater": {"POIs/good.blocks.nim": 100.0}}


PLACEHOLDERS_XML = """<?xml version="1.0" encoding="UTF-8"?>
<blockplaceholders>
  <placeholder name="cntVendingMachine2RandomLootHelper">
    <block name="cntVendingMachine2Broken" prob=".66"/>
    <block name="cntVendingMachine2" prob=".33"/>
  </placeholder>
  <placeholder name="cntVendingTraderSnacksRandomLootHelper">
    <block name="cntVendingMachineSnacksFullBroken" sandboxoption="!VendingEnabled"/>
    <block name="cntVendingMachineSnacksFull" sandboxoption="VendingEnabled"/>
  </placeholder>
  <placeholder name="cntDefaultProbHelper">
    <block name="cntVendingMachine2"/>
    <block name="cntVendingMachine2Broken" prob="1"/>
  </placeholder>
</blockplaceholders>
"""


def test_load_placeholder_targets_probabilities_and_disabled_options(tmp_path):
    xml = tmp_path / "blockplaceholders.xml"
    xml.write_text(PLACEHOLDERS_XML, encoding="utf-8")
    mapping = blocks.load_placeholder_targets(xml, TARGET_BLOCKS)
    assert mapping["cntVendingMachine2RandomLootHelper"]["cntVendingMachine2"] == pytest.approx(
        33.3333333
    )
    assert mapping["cntVendingTraderSnacksRandomLootHelper"]["cntVendingMachineSnacksFull"] == 100.0
    assert mapping["cntDefaultProbHelper"]["cntVendingMachine2"] == 50.0
    assert "cntVendingMachine2Broken" not in mapping.get("cntVendingMachine2RandomLootHelper", {})

    # Defensive behavior for missing/malformed config
    assert blocks.load_placeholder_targets(None, TARGET_BLOCKS) == {}
    assert blocks.load_placeholder_targets(tmp_path / "missing.xml", TARGET_BLOCKS) == {}
    bad = tmp_path / "bad.xml"
    bad.write_text("<blockplaceholders><placeholder>", encoding="utf-8")
    assert blocks.load_placeholder_targets(bad, TARGET_BLOCKS) == {}


def test_placeholder_matches_and_chances_in_cache(tmp_path):
    prefabs = tmp_path / "Prefabs"
    make_blocks_nim(prefabs / "a.blocks.nim", ["cntVendingMachine2RandomLootHelper"])
    make_blocks_nim(prefabs / "trader_bob.blocks.nim", ["cntVendingTraderSnacksRandomLootHelper"])
    make_blocks_nim(
        prefabs / "b.blocks.nim", ["cntVendingMachine2", "cntVendingMachine2RandomLootHelper"]
    )
    xml = tmp_path / "blockplaceholders.xml"
    xml.write_text(PLACEHOLDERS_XML, encoding="utf-8")
    out = tmp_path / "appdata" / "block_cache.json"

    write_block_cache_json(prefabs, out, TARGET_BLOCKS, recursive=True, placeholder_path=xml)
    cache = load_block_cache(out)
    assert cache["cntVendingMachine2"]["a.blocks.nim"] == pytest.approx(100 / 3)
    assert cache["cntVendingMachine2"]["b.blocks.nim"] == 100.0  # direct wins
    assert cache["cntVendingMachineSnacksFull"] == {"trader_bob.blocks.nim": 100.0}
    assert blocks.prefab_chances_for_block(cache, "cntVendingMachine2")["a"] == pytest.approx(
        100 / 3
    )
    assert blocks.prefab_chances_for_block(cache, "cntVendingMachine2")["b"] == 100.0

    # placeholder config change invalidates cache and rescan
    reads: list[str] = []
    real_iter = blocks.iter_blocks_nim

    def spy(path, **kwargs):
        reads.append(Path(path).name)
        return real_iter(path, **kwargs)

    monkeypatch = pytest.MonkeyPatch()
    monkeypatch.setattr(blocks, "iter_blocks_nim", spy)
    try:
        write_block_cache_json(prefabs, out, TARGET_BLOCKS, recursive=True, placeholder_path=xml)
        assert reads == []
        xml.write_text(
            '<blockplaceholders><placeholder name="cntVendingMachine2RandomLootHelper">'
            '<block name="cntVendingMachine2" prob=".5"/>'
            '<block name="cntVendingMachine2Broken" prob=".5"/>'
            "</placeholder></blockplaceholders>",
            encoding="utf-8",
        )
        write_block_cache_json(prefabs, out, TARGET_BLOCKS, recursive=True, placeholder_path=xml)
        assert sorted(reads) == ["a.blocks.nim", "b.blocks.nim", "trader_bob.blocks.nim"]
        assert load_block_cache(out)["cntVendingMachine2"]["a.blocks.nim"] == 50.0
    finally:
        monkeypatch.undo()


def test_default_game_root_resolves_placeholders(tmp_path, monkeypatch):
    monkeypatch.setenv("APPDATA", str(tmp_path / "appdata"))
    monkeypatch.setenv("ProgramFiles(x86)", str(tmp_path / "pf"))
    localization = tmp_path / "custom" / "Data" / "Config" / "Localization.csv"
    prefabs = tmp_path / "custom" / "Data" / "Prefabs"
    xml = tmp_path / "custom" / "Data" / "Config" / "blockplaceholders.xml"
    localization.parent.mkdir(parents=True)
    localization.write_text("", encoding="utf-8")
    prefabs.mkdir(parents=True)
    xml.write_text(PLACEHOLDERS_XML, encoding="utf-8")
    make_blocks_nim(prefabs / "shop.blocks.nim", ["cntVendingMachine2RandomLootHelper"])

    assert blocks.default_blockplaceholders_path(localization) == xml
    cache = build_block_cache(default_prefabs_dir(localization), localization_path=localization)
    assert cache["cntVendingMachine2"] == {"shop.blocks.nim": pytest.approx(100 / 3)}


def _linux_home(monkeypatch, tmp_path, xdg=None):
    monkeypatch.setattr(paths.sys, "platform", "linux")
    monkeypatch.setenv("HOME", str(tmp_path))
    if xdg is None:
        monkeypatch.delenv("XDG_DATA_HOME", raising=False)
    else:
        monkeypatch.setenv("XDG_DATA_HOME", str(xdg))
    return tmp_path


def test_linux_default_game_dir_prefers_snap_then_xdg(monkeypatch, tmp_path):
    home = _linux_home(monkeypatch, tmp_path)
    xdg = tmp_path / "xdg-data"
    game = "7 Days To Die"
    snap = home / f"snap/steam/common/.local/share/Steam/steamapps/common/{game}"
    xdg_game = xdg / f"Steam/steamapps/common/{game}"
    steam_link = home / f".steam/steam/steamapps/common/{game}"
    flatpak = home / f".var/app/com.valvesoftware.Steam/.local/share/Steam/steamapps/common/{game}"
    for root in (snap, xdg_game, steam_link, flatpak):
        (root / "Data").mkdir(parents=True)
    monkeypatch.setenv("XDG_DATA_HOME", str(xdg))

    assert blocks.default_game_dir() == snap
    (snap / "Data").rmdir()
    assert blocks.default_game_dir() == xdg_game
    (xdg_game / "Data").rmdir()
    assert blocks.default_game_dir() == steam_link
    (steam_link / "Data").rmdir()
    assert blocks.default_game_dir() == flatpak


def test_linux_game_dir_requires_data_subfolder(monkeypatch, tmp_path):
    home = _linux_home(monkeypatch, tmp_path)
    snap = home / "snap/steam/common/.local/share/Steam/steamapps/common/7 Days To Die"
    snap.mkdir(parents=True)
    assert blocks.default_game_dir() is None
    assert default_prefabs_dir() is None

    xdg_game = home / ".local/share/Steam/steamapps/common/7 Days To Die"
    (xdg_game / "Data").mkdir(parents=True)
    assert blocks.default_game_dir() == xdg_game


def test_linux_prefabs_and_placeholders_from_snap_game(monkeypatch, tmp_path):
    home = _linux_home(monkeypatch, tmp_path)
    game = home / "snap/steam/common/.local/share/Steam/steamapps/common/7 Days To Die"
    prefabs = game / "Data" / "Prefabs"
    make_blocks_nim(prefabs / "POIs" / "snap_shop.blocks.nim", ["cntVendingMachine"])
    xml = game / "Data" / "Config" / "blockplaceholders.xml"
    xml.parent.mkdir(parents=True)
    xml.write_text(PLACEHOLDERS_XML, encoding="utf-8")

    assert blocks.default_game_dir() == game
    assert default_prefabs_dir() == prefabs
    assert blocks.default_blockplaceholders_path() == xml

    selected = game / "Data" / "Config" / "Localization.csv"
    selected.write_text("", encoding="utf-8")
    cache = build_block_cache(default_prefabs_dir(), localization_path=selected)
    assert cache == {"cntVendingMachine": {"POIs/snap_shop.blocks.nim": 100.0}}
