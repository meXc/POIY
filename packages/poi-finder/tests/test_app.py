"""Headless smoke test of the Tkinter app against the test fixtures."""

import csv
import json
import shutil
from types import SimpleNamespace

import pytest

tk = pytest.importorskip("tkinter")

from pathlib import Path

from poi_core import paths
from poi_core.blocks import (
    BLOCK_PREFIX_STRUCT,
    HEADER_STRUCT,
    TARGET_BLOCKS,
    default_block_cache_path,
)
from poi_core.localization import clear_localization_cache, default_localization_path
from poi_core.previews import clear_preview_cache
from poi_finder.map_view import (
    CANVAS_SIZE,
    LEGEND_TEXT,
    NO_PREVIEW_MESSAGE,
    PREVIEW_MAX_SIZE,
    SELECTED_OUTLINE,
    SELECTED_OUTLINE_WIDTH,
    map_pixel,
)
from poi_finder.app import (
    BLOCK_FILTER_ALL,
    DISABLED_MESSAGE,
    PROMPT_MESSAGE,
    PoiFinderApp,
    block_option_label,
    main,
    resolve_localization_path,
)

CSV_FIXTURE = "Key,File,Type,UsedInMainMenu,NoTranslate,KeepLoaded,english\narmy_camp_07,POI,POIName,,x,x,Army Camp\n"


@pytest.fixture(scope="module")
def root():
    try:
        r = tk.Tk()
    except tk.TclError:
        pytest.skip("no display available for Tkinter")
    r.withdraw()
    yield r
    r.destroy()


@pytest.fixture()
def app(root, fixture_saves_root):
    instance = PoiFinderApp(root, fixture_saves_root)
    yield instance, root


def test_server_listed_with_address(app):
    app_instance, root = app
    children = app_instance.server_list.get_children()
    assert len(children) == 1
    label = app_instance.server_list.item(children[0], "values")[0]
    assert "2026_06_29" in label
    assert "157.90.181.56:26928" in label


def test_select_server_shows_count(app):
    app_instance, root = app
    app_instance.server_list.selection_set(app_instance.server_list.get_children()[0])
    app_instance.on_server_select()
    assert app_instance.index is not None
    text = app_instance.count_label.cget("text")
    assert text.startswith(f"{len(app_instance.index.records)} POIs")


def test_search_copy_and_export(app):
    app_instance, root = app
    app_instance.server_list.selection_set(app_instance.server_list.get_children()[0])
    app_instance.on_server_select()

    app_instance.search_var.set("army")
    assert any(r.name == "army_camp_07" for r in app_instance.filtered)

    for category, var in app_instance.category_vars.items():
        var.set(category == "city")
    app_instance.search_var.set("ham")
    assert [r.name for r in app_instance.filtered] == ["Hamburg"]

    app_instance.category_vars["prefab"].set(True)
    app_instance.search_var.set("army_camp_07")
    row = next(
        i for i, r in enumerate(app_instance.filtered) if (r.x, r.y, r.z) == (3177.0, 31.0, 3648.0)
    )
    app_instance.results.selection_set(str(row))
    app_instance.copy_selected()
    assert root.clipboard_get() == "3177,31,3648"

    out = Path("tmp_export.csv")
    app_instance.export_to_path(out)
    rows = list(csv.reader(out.read_text(encoding="utf-8").splitlines()))
    assert rows[0] == ["name", "category", "x", "y", "z"]
    assert any(r[0] == "army_camp_07" for r in rows[1:])
    out.unlink()


def test_export_empty_results(tmp_path):
    root = tk.Tk()
    root.withdraw()
    app_instance = PoiFinderApp(root, tmp_path)
    try:
        with pytest.raises(ValueError, match="Nothing to export"):
            app_instance.export_to_path(tmp_path / "out.csv")
    finally:
        root.destroy()
    assert not (tmp_path / "out.csv").exists()


def test_empty_root_message(app):
    app_instance, root = app
    app_instance.set_saves_root(Path(app_instance.root_path.parent) / "nothing-here")
    assert "No servers found" in app_instance.count_label.cget("text")
    assert app_instance.server_list.get_children() == ()


def test_default_found_skips_prompt(tmp_path, monkeypatch):
    monkeypatch.setattr(paths.sys, "platform", "win32")
    monkeypatch.setenv("ProgramFiles(x86)", str(tmp_path))
    steam = tmp_path / "Steam" / "steamapps" / "common" / "7 Days To Die" / "Data" / "Config"
    steam.mkdir(parents=True)
    default_csv = steam / "Localization.csv"
    default_csv.write_text(CSV_FIXTURE, encoding="utf-8")
    asked = []
    path = resolve_localization_path(
        default_localization_path(),
        lambda message: asked.append(message) and "",
        lambda message: None,
    )
    assert path == default_csv
    assert asked == []


def test_user_selects_path_when_default_missing(tmp_path):
    picked = tmp_path / "Localization.csv"
    picked.write_text(CSV_FIXTURE, encoding="utf-8")
    asked = []
    path = resolve_localization_path(
        tmp_path / "missing.csv",
        lambda message: (asked.append(message), picked)[1],
        lambda message: None,
    )
    assert path == picked
    assert asked == [PROMPT_MESSAGE]


def test_cancel_shows_disabled_message(tmp_path):
    notified = []
    path = resolve_localization_path(
        tmp_path / "missing.csv",
        lambda message: "",
        lambda message: notified.append(message),
    )
    assert path is None
    assert notified == [DISABLED_MESSAGE]


def test_directory_selection_resolves_subpath(tmp_path):
    inner = tmp_path / "Data" / "Config"
    inner.mkdir(parents=True)
    inner_csv = inner / "Localization.csv"
    inner_csv.write_text(CSV_FIXTURE, encoding="utf-8")
    path = resolve_localization_path(
        tmp_path / "missing.csv",
        lambda message: tmp_path,
        lambda message: None,
    )
    assert path == inner_csv


def _localized_app(root, saves_root, localization):
    return PoiFinderApp(root, saves_root, localization)


def test_localized_search_and_display(root, fixture_saves_root, fixture_localization):
    clear_localization_cache()
    instance = _localized_app(root, fixture_saves_root, fixture_localization)
    instance.server_list.selection_set(instance.server_list.get_children()[0])
    instance.on_server_select()
    assert instance.localization is not None
    instance.search_var.set("camp")
    assert any(r.name == "army_camp_07" for r in instance.filtered)
    rows = [instance.results.item(iid, "values") for iid in instance.results.get_children()]
    assert any(row[1] == "Fort Rush" for row in rows)
    clear_localization_cache()


def test_disabled_localization_keeps_raw_search(root, fixture_saves_root):
    instance = PoiFinderApp(root, fixture_saves_root)
    assert instance.localization is None
    instance.server_list.selection_set(instance.server_list.get_children()[0])
    instance.on_server_select()
    instance.search_var.set("army_camp_07")
    assert any(r.name == "army_camp_07" for r in instance.filtered)
    instance.search_var.set("camp")
    assert any(r.name == "army_camp_07" for r in instance.filtered)
    assert all("camp" in r.name.lower() for r in instance.filtered)


def test_cli_accepts_localization_flag(capsys, fixture_saves_root, fixture_localization):
    code = main(
        ["--root", str(fixture_saves_root), "--list", "--localization", str(fixture_localization)]
    )
    assert code == 0
    assert "2026_06_29" in capsys.readouterr().out


def test_linux_default_found_skips_prompt(tmp_path, monkeypatch):
    monkeypatch.setattr(paths.sys, "platform", "linux")
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.delenv("XDG_DATA_HOME", raising=False)
    default_csv = (
        tmp_path
        / "snap/steam/common/.local/share/Steam/steamapps/common/7 Days To Die"
        / "Data/Config/Localization.csv"
    )
    default_csv.parent.mkdir(parents=True)
    default_csv.write_text(CSV_FIXTURE, encoding="utf-8")
    asked = []
    path = resolve_localization_path(
        default_localization_path(),
        lambda message: asked.append(message) and "",
        lambda message: None,
    )
    assert path == default_csv
    assert asked == []


def test_linux_default_missing_prompts_and_cancel_disables(tmp_path, monkeypatch):
    monkeypatch.setattr(paths.sys, "platform", "linux")
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.delenv("XDG_DATA_HOME", raising=False)
    assert default_localization_path() is None
    asked = []
    notices = []
    path = resolve_localization_path(
        default_localization_path(),
        lambda message: asked.append(message) and "",
        lambda message: notices.append(message),
    )
    assert path is None
    assert asked == [PROMPT_MESSAGE]
    assert notices == [DISABLED_MESSAGE]


def test_cli_root_overrides_linux_discovery(capsys, fixture_saves_root, tmp_path, monkeypatch):
    monkeypatch.setattr(paths.sys, "platform", "linux")
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.delenv("XDG_DATA_HOME", raising=False)
    snap_saves = tmp_path / "snap/steam/common/.local/share/7DaysToDie/SavesLocal"
    snap_saves.mkdir(parents=True)
    code = main(["--root", str(fixture_saves_root), "--list"])
    assert code == 0
    assert "2026_06_29" in capsys.readouterr().out


PREFABS_FIXTURE = '<prefabs><decoration name="test_poi" position="100,0,100" /></prefabs>'


def _select_first_server(app_instance):
    app_instance.server_list.selection_set(app_instance.server_list.get_children()[0])
    app_instance.on_server_select()


def _tmp_server(tmp_path, fixture_server, with_biomes=False, with_map_info=True):
    world = tmp_path / "server1" / "World"
    world.mkdir(parents=True)
    (world / "prefabs.xml").write_text(PREFABS_FIXTURE, encoding="utf-8")
    if with_biomes:
        shutil.copy(fixture_server / "World" / "biomes.png", world / "biomes.png")
    if with_map_info:
        shutil.copy(fixture_server / "World" / "map_info.xml", world / "map_info.xml")
    return tmp_path


def test_map_shown_for_fixture_server(app):
    app_instance, root = app
    _select_first_server(app_instance)
    assert app_instance.map_panel.image is not None
    assert app_instance.map_panel.size == (10240.0, 10240.0)
    assert app_instance.map_panel.canvas.find_withtag("map")
    assert app_instance.map_panel.status.cget("text") == ""


def test_checkbox_toggle_and_multi_select(app):
    app_instance, root = app
    _select_first_server(app_instance)
    app_instance.search_var.set("army")
    records = list(app_instance.filtered)
    assert len(records) >= 2
    app_instance.toggle_check(records[0])
    app_instance.toggle_check(records[1])
    assert len(app_instance.checked) == 2
    assert app_instance.results.item("0", "values")[0] == "☑"
    assert app_instance.results.item("1", "values")[0] == "☑"
    assert len(app_instance.map_panel.canvas.find_withtag("marker")) == 4
    app_instance.toggle_check(records[0])
    assert records[0] not in app_instance.checked
    assert len(app_instance.map_panel.canvas.find_withtag("marker")) == 2


def test_copy_still_works_with_checkbox_column(app):
    app_instance, root = app
    _select_first_server(app_instance)
    app_instance.search_var.set("army_camp_07")
    row = next(
        i for i, r in enumerate(app_instance.filtered) if (r.x, r.y, r.z) == (3177.0, 31.0, 3648.0)
    )
    app_instance.results.selection_set(str(row))
    app_instance.copy_selected()
    assert root.clipboard_get() == "3177,31,3648"


def test_search_narrowing_drops_checked(app):
    app_instance, root = app
    _select_first_server(app_instance)
    app_instance.search_var.set("army")
    record = next(r for r in app_instance.filtered if r.name == "army_camp_07")
    app_instance.toggle_check(record)
    assert len(app_instance.map_panel.canvas.find_withtag("marker")) == 2
    app_instance.search_var.set("ham")
    assert record not in app_instance.filtered
    assert record not in app_instance.checked
    assert len(app_instance.map_panel.canvas.find_withtag("marker")) == 0
    app_instance.search_var.set("camp")
    assert record in app_instance.filtered
    assert len(app_instance.map_panel.canvas.find_withtag("marker")) == 0


def test_clear_all_checks(app):
    app_instance, root = app
    _select_first_server(app_instance)
    app_instance.search_var.set("army")
    app_instance.toggle_check(app_instance.filtered[0])
    app_instance.toggle_check(app_instance.filtered[1])
    app_instance.clear_all_checks()
    assert app_instance.checked == set()
    rows = [app_instance.results.item(iid, "values") for iid in app_instance.results.get_children()]
    assert all(row[0] == "☐" for row in rows)
    assert len(app_instance.map_panel.canvas.find_withtag("marker")) == 0


def test_missing_biomes_shows_message(tmp_path, root, fixture_server):
    root_dir = _tmp_server(tmp_path, fixture_server, with_biomes=False)
    app_instance = PoiFinderApp(root, root_dir)
    _select_first_server(app_instance)
    assert app_instance.map_panel.status.cget("text") == "no map available"
    assert app_instance.map_panel.image is None
    assert app_instance.index is not None


def test_missing_map_info_no_markers(tmp_path, root, fixture_server):
    root_dir = _tmp_server(tmp_path, fixture_server, with_biomes=True, with_map_info=False)
    app_instance = PoiFinderApp(root, root_dir)
    _select_first_server(app_instance)
    assert app_instance.map_panel.status.cget("text") == "positions cannot be placed"
    record = app_instance.filtered[0]
    app_instance.toggle_check(record)
    assert len(app_instance.map_panel.canvas.find_withtag("marker")) == 0


def test_click_on_sel_column_toggles(app):
    app_instance, root = app
    _select_first_server(app_instance)
    app_instance.search_var.set("army")
    record = app_instance.filtered[0]
    app_instance.results.identify_column = lambda x: "#sel"
    app_instance.results.identify_row = lambda y: "0"
    app_instance.on_checkbox_click(SimpleNamespace(x=10, y=20))
    assert record in app_instance.checked
    assert app_instance.results.item("0", "values")[0] == "☑"
    assert len(app_instance.map_panel.canvas.find_withtag("marker")) == 2
    app_instance.results.identify_column = lambda x: "#1"
    app_instance.on_checkbox_click(SimpleNamespace(x=10, y=20))
    assert record not in app_instance.checked
    assert app_instance.results.item("0", "values")[0] == "☐"
    assert len(app_instance.map_panel.canvas.find_withtag("marker")) == 0


def test_click_outside_sel_column_does_not_toggle(app):
    app_instance, root = app
    _select_first_server(app_instance)
    app_instance.search_var.set("army")
    app_instance.results.identify_column = lambda x: "#2"
    app_instance.results.identify_row = lambda y: "0"
    app_instance.on_checkbox_click(SimpleNamespace(x=100, y=20))
    assert app_instance.checked == set()


def test_space_toggles_selected_row(app):
    app_instance, root = app
    _select_first_server(app_instance)
    app_instance.search_var.set("army")
    app_instance.results.selection_set("1")
    app_instance.toggle_selected()
    assert app_instance.filtered[1] in app_instance.checked
    assert app_instance.results.item("1", "values")[0] == "☑"
    assert len(app_instance.map_panel.canvas.find_withtag("marker")) == 2
    app_instance.toggle_selected()
    assert app_instance.checked == set()
    assert len(app_instance.map_panel.canvas.find_withtag("marker")) == 0


def test_coords_column_shows_in_game_notation(tmp_path, root):
    world = tmp_path / "server1" / "World"
    world.mkdir(parents=True)
    (world / "prefabs.xml").write_text(
        "<prefabs>"
        '<decoration name="pos" position="300,0,400" />'
        '<decoration name="neg" position="-300,0,-400" />'
        '<decoration name="zero" position="0,0,0" />'
        "</prefabs>",
        encoding="utf-8",
    )
    app_instance = PoiFinderApp(root, tmp_path)
    _select_first_server(app_instance)
    rows = {
        row[1]: row[7]
        for row in (
            app_instance.results.item(iid, "values") for iid in app_instance.results.get_children()
        )
    }
    assert rows["pos"] == "E 300 - N 400"
    assert rows["neg"] == "W 300 - S 400"
    assert rows["zero"] == "E 0 - N 0"


def _canvas_items(canvas, item_type):
    return [i for i in canvas.find_withtag("marker") if canvas.type(i) == item_type]


def _label_texts(canvas):
    return [canvas.itemcget(t, "text") for t in _canvas_items(canvas, "text")]


def test_city_checked_draws_rectangle_center_and_label(app):
    app_instance, root = app
    _select_first_server(app_instance)
    app_instance.search_var.set("rostock")
    record = next(r for r in app_instance.filtered if r.name == "Rostock")
    app_instance.toggle_check(record)
    panel = app_instance.map_panel
    canvas = panel.canvas
    rects = _canvas_items(canvas, "rectangle")
    ovals = _canvas_items(canvas, "oval")
    assert len(rects) == 1
    assert len(ovals) == 1
    assert _label_texts(canvas) == ["Rostock"]
    size_x, size_z = panel.size
    width = panel.image.width() * panel.scale
    height = panel.image.height() * panel.scale
    offset_x = (CANVAS_SIZE - panel.image.width()) / 2
    offset_y = (CANVAS_SIZE - panel.image.height()) / 2
    cx, cy = map_pixel(record.x, record.z, size_x, size_z, width, height)
    cx = offset_x + cx / panel.scale
    cy = offset_y + cy / panel.scale
    c1x, c1y = map_pixel(record.corner1[0], record.corner1[2], size_x, size_z, width, height)
    c2x, c2y = map_pixel(record.corner2[0], record.corner2[2], size_x, size_z, width, height)
    x1, y1, x2, y2 = canvas.coords(rects[0])
    assert (x1, y1, x2, y2) == pytest.approx(
        (
            min(offset_x + c1x / panel.scale, offset_x + c2x / panel.scale),
            min(offset_y + c1y / panel.scale, offset_y + c2y / panel.scale),
            max(offset_x + c1x / panel.scale, offset_x + c2x / panel.scale),
            max(offset_y + c1y / panel.scale, offset_y + c2y / panel.scale),
        )
    )
    ox1, oy1, ox2, oy2 = canvas.coords(ovals[0])
    assert ((ox1 + ox2) / 2, (oy1 + oy2) / 2) == pytest.approx((cx, cy))
    app_instance.toggle_check(record)
    assert len(canvas.find_withtag("marker")) == 0


def test_prefab_label_next_to_marker(app):
    app_instance, root = app
    _select_first_server(app_instance)
    app_instance.search_var.set("army_camp_07")
    record = next(r for r in app_instance.filtered if (r.x, r.y, r.z) == (3177.0, 31.0, 3648.0))
    app_instance.toggle_check(record)
    assert _label_texts(app_instance.map_panel.canvas) == ["army_camp_07"]
    app_instance.toggle_check(record)
    assert len(app_instance.map_panel.canvas.find_withtag("marker")) == 0


def test_localized_label_used(root, fixture_saves_root, fixture_localization):
    clear_localization_cache()
    instance = _localized_app(root, fixture_saves_root, fixture_localization)
    instance.server_list.selection_set(instance.server_list.get_children()[0])
    instance.on_server_select()
    instance.search_var.set("army_camp_07")
    record = next(r for r in instance.filtered if r.name == "army_camp_07")
    instance.toggle_check(record)
    assert _label_texts(instance.map_panel.canvas) == ["Fort Rush"]
    clear_localization_cache()


def test_city_row_shows_zone_center(app):
    app_instance, root = app
    _select_first_server(app_instance)
    app_instance.search_var.set("rostock")
    record = next(r for r in app_instance.filtered if r.name == "Rostock")
    row = app_instance.results.item(str(app_instance.filtered.index(record)), "values")
    assert [float(row[4]), float(row[5]), float(row[6])] == [1773.5, 0.0, 4364.5]


BLOCK_LOCALIZATION_CSV = (
    "Key,File,Type,UsedInMainMenu,NoTranslate,KeepLoaded,english\n"
    "army_camp_07,POI,POIName,,x,x,Fort Rush\n"
    "cntVendingMachine,blocks,Container,,,,Player Vending Machine\n"
    "cntVendingMachineTrader,blocks,Container,,,,Vending Machine Rental\n"
    "cntVendingMachine2,blocks,Container,,,,Vending Machine\n"
    "cntVendingMachineEnergy,blocks,Container,,,,Vending Machine\n"
    "cntVendingMachineWater,blocks,Container,,,,Vending Machine\n"
    "cntVendingMachineSnacksFull,blocks,Block,,,,Vending Machine\n"
)


def make_nim(path: Path, names: list[str]) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = bytearray(HEADER_STRUCT.pack(1, len(names)))
    for i, name in enumerate(names):
        encoded = name.encode("utf-8")
        payload.extend(BLOCK_PREFIX_STRUCT.pack(22461 + i, len(encoded)))
        payload.extend(encoded)
    path.write_bytes(payload)
    return path


def _block_test_server(tmp_path, monkeypatch, fixture_server, *, with_cache=True):
    monkeypatch.setenv("APPDATA", str(tmp_path / "appdata"))
    monkeypatch.setenv("ProgramFiles(x86)", str(tmp_path / "empty_pf"))
    game = tmp_path / "game"
    config = game / "Data" / "Config"
    prefabs_dir = game / "Data" / "Prefabs"
    config.mkdir(parents=True)
    prefabs_dir.mkdir(parents=True)
    localization = config / "Localization.csv"
    localization.write_text(BLOCK_LOCALIZATION_CSV, encoding="utf-8")

    world = tmp_path / "saves" / "server1" / "World"
    world.mkdir(parents=True)
    (world / "prefabs.xml").write_text(
        "<prefabs>"
        '<decoration name="shop_01" position="100,0,100" />'
        '<decoration name="shop_02" position="200,0,200" />'
        '<decoration name="trader_bob" position="300,0,300" />'
        "</prefabs>",
        encoding="utf-8",
    )
    (world / "zones.json").write_text("[]", encoding="utf-8")
    (world / "spawnpoints.xml").write_text("<spawnpoints />", encoding="utf-8")
    shutil.copy(fixture_server / "World" / "biomes.png", world / "biomes.png")
    shutil.copy(fixture_server / "World" / "map_info.xml", world / "map_info.xml")
    if with_cache:
        make_nim(
            prefabs_dir / "POIs" / "shop_01.blocks.nim",
            ["cntVendingMachine2", "cntVendingMachine2RandomLootHelper"],
        )
        make_nim(
            prefabs_dir / "POIs" / "shop_02.blocks.nim",
            ["cntVendingMachine2Broken", "cntVendingMachineEnergy"],
        )
        make_nim(prefabs_dir / "POIs" / "trader_bob.blocks.nim", ["cntVendingMachineTrader"])
    return tmp_path / "saves", localization


def test_block_dropdown_default_and_labels(root, tmp_path, fixture_saves_root):
    plain = PoiFinderApp(root, fixture_saves_root)
    assert plain.block_var.get() == BLOCK_FILTER_ALL
    assert list(plain.block_combo["values"]) == [BLOCK_FILTER_ALL, *TARGET_BLOCKS]

    loc = tmp_path / "Localization.csv"
    loc.write_text(BLOCK_LOCALIZATION_CSV, encoding="utf-8")
    clear_localization_cache()
    localized = PoiFinderApp(root, fixture_saves_root, loc)
    labels = list(localized.block_combo["values"])
    assert labels[0] == BLOCK_FILTER_ALL
    assert labels[1:] == [
        "Player Vending Machine (cntVendingMachine)",
        "Vending Machine Rental (cntVendingMachineTrader)",
        "Vending Machine (cntVendingMachine2)",
        "Vending Machine (cntVendingMachineEnergy)",
        "Vending Machine (cntVendingMachineWater)",
        "Vending Machine (cntVendingMachineSnacksFull)",
    ]
    assert len(set(labels[1:])) == len(TARGET_BLOCKS)
    clear_localization_cache()


def test_block_filter_combines_with_search_map_and_export(
    root, tmp_path, monkeypatch, fixture_server
):
    saves_root, localization = _block_test_server(tmp_path, monkeypatch, fixture_server)
    clear_localization_cache()
    instance = PoiFinderApp(root, saves_root, localization)
    _select_first_server(instance)
    assert len(instance.filtered) == 3

    instance.block_var.set(block_option_label("cntVendingMachine2", instance.localization))
    assert [r.name for r in instance.filtered] == ["shop_01"]
    assert default_block_cache_path().is_file()

    instance.search_var.set("shop")
    assert [r.name for r in instance.filtered] == ["shop_01"]
    instance.search_var.set("trader")
    assert instance.filtered == []
    instance.search_var.set("")

    instance.toggle_check(instance.filtered[0])
    assert len(instance.map_panel.canvas.find_withtag("marker")) == 2
    out = tmp_path / "filtered.csv"
    instance.export_to_path(out)
    rows = list(csv.reader(out.read_text(encoding="utf-8").splitlines()))
    assert rows == [
        ["name", "category", "x", "y", "z"],
        ["shop_01", "prefab", "100.0", "0.0", "100.0"],
    ]

    instance.block_var.set(block_option_label("cntVendingMachineWater", instance.localization))
    assert instance.filtered == []
    instance.block_var.set(BLOCK_FILTER_ALL)
    assert {r.name for r in instance.filtered} == {"shop_01", "shop_02", "trader_bob"}
    clear_localization_cache()


def test_block_filter_handles_cache_write_error(root, tmp_path, monkeypatch, fixture_server):
    import poi_finder.app as app_module

    saves_root, localization = _block_test_server(
        tmp_path, monkeypatch, fixture_server, with_cache=False
    )
    clear_localization_cache()
    instance = PoiFinderApp(root, saves_root, localization)
    _select_first_server(instance)

    def fail_build(*_args, **_kwargs):
        raise OSError("denied")

    monkeypatch.setattr(app_module, "build_block_cache", fail_build)
    instance.block_var.set(block_option_label("cntVendingMachine2", instance.localization))
    assert instance.filtered == []
    assert instance.block_var.get() == "Vending Machine (cntVendingMachine2)"
    clear_localization_cache()


def test_chance_column_shows_placeholder_percentage_and_blank_without_filter(
    root, tmp_path, monkeypatch, fixture_server
):
    saves_root, localization = _block_test_server(tmp_path, monkeypatch, fixture_server)
    game = localization.parent.parent
    (game / "Config" / "blockplaceholders.xml").write_text(
        '<blockplaceholders><placeholder name="cntVendingMachine2RandomLootHelper">'
        '<block name="cntVendingMachine2Broken" prob=".66"/>'
        '<block name="cntVendingMachine2" prob=".33"/>'
        "</placeholder></blockplaceholders>",
        encoding="utf-8",
    )
    make_nim(
        game / "Prefabs" / "POIs" / "shop_03.blocks.nim",
        ["cntVendingMachine2RandomLootHelper"],
    )
    world = saves_root / "server1" / "World"
    (world / "prefabs.xml").write_text(
        (world / "prefabs.xml")
        .read_text(encoding="utf-8")
        .replace("</prefabs>", '<decoration name="shop_03" position="400,0,400" /></prefabs>'),
        encoding="utf-8",
    )
    clear_localization_cache()
    instance = PoiFinderApp(root, saves_root, localization)
    _select_first_server(instance)

    def chances_for(name: str) -> str:
        row = next(
            instance.results.item(iid, "values")
            for iid in instance.results.get_children()
            if instance.results.item(iid, "values")[1] == name
        )
        return row[3]

    assert chances_for("shop_01") == ""
    assert chances_for("shop_03") == ""

    instance.block_var.set(block_option_label("cntVendingMachine2", instance.localization))
    assert {r.name for r in instance.filtered} == {"shop_01", "shop_03"}
    assert chances_for("shop_01") == "100%"
    assert chances_for("shop_03") == "33.33%"

    out = tmp_path / "filtered.csv"
    instance.export_to_path(out)
    rows = list(csv.reader(out.read_text(encoding="utf-8").splitlines()))
    assert rows[0] == ["name", "category", "x", "y", "z"]

    instance.block_var.set(BLOCK_FILTER_ALL)
    assert chances_for("shop_01") == ""
    clear_localization_cache()


def test_only_100_percent_checkbox_filters_vending_results(
    root, tmp_path, monkeypatch, fixture_server
):
    saves_root, localization = _block_test_server(tmp_path, monkeypatch, fixture_server)
    game = localization.parent.parent
    (game / "Config" / "blockplaceholders.xml").write_text(
        "<blockplaceholders>"
        '<placeholder name="cntVendingMachine2RandomLootHelper">'
        '<block name="cntVendingMachine2Broken" prob=".66"/>'
        '<block name="cntVendingMachine2" prob=".33"/>'
        "</placeholder>"
        '<placeholder name="cntVendingTraderSnacksRandomLootHelper">'
        '<block name="cntVendingMachineSnacksFullBroken" sandboxoption="!VendingEnabled"/>'
        '<block name="cntVendingMachineSnacksFull" sandboxoption="VendingEnabled"/>'
        "</placeholder>"
        "</blockplaceholders>",
        encoding="utf-8",
    )
    make_nim(
        game / "Prefabs" / "POIs" / "shop_03.blocks.nim",
        ["cntVendingMachine2RandomLootHelper"],
    )
    make_nim(
        game / "Prefabs" / "POIs" / "trader_bob.blocks.nim",
        ["cntVendingMachineTrader", "cntVendingTraderSnacksRandomLootHelper"],
    )
    world = saves_root / "server1" / "World"
    (world / "prefabs.xml").write_text(
        (world / "prefabs.xml")
        .read_text(encoding="utf-8")
        .replace("</prefabs>", '<decoration name="shop_03" position="400,0,400" /></prefabs>'),
        encoding="utf-8",
    )
    clear_localization_cache()
    instance = PoiFinderApp(root, saves_root, localization)
    _select_first_server(instance)

    assert instance.only_100_var.get() is False
    assert len(instance.filtered) == 4

    instance.block_var.set(block_option_label("cntVendingMachine2", instance.localization))
    assert {r.name for r in instance.filtered} == {"shop_01", "shop_03"}
    instance.only_100_var.set(True)
    instance.refilter()
    assert [r.name for r in instance.filtered] == ["shop_01"]
    assert instance.results.item("0", "values")[3] == "100%"

    # Trader-enabled working machine placeholder (100%) stays visible.
    instance.block_var.set(block_option_label("cntVendingMachineSnacksFull", instance.localization))
    assert [r.name for r in instance.filtered] == ["trader_bob"]
    instance.search_var.set("trader")
    out = tmp_path / "filtered.csv"
    instance.export_to_path(out)
    assert list(csv.reader(out.read_text(encoding="utf-8").splitlines())) == [
        ["name", "category", "x", "y", "z"],
        ["trader_bob", "prefab", "300.0", "0.0", "300.0"],
    ]
    instance.search_var.set("")

    # Checkbox has no effect when no vending-machine block filter is active.
    instance.block_var.set(BLOCK_FILTER_ALL)
    assert len(instance.filtered) == 4

    instance.block_var.set(block_option_label("cntVendingMachine2", instance.localization))
    instance.only_100_var.set(False)
    instance.refilter()
    assert {r.name for r in instance.filtered} == {"shop_01", "shop_03"}
    clear_localization_cache()


def _make_jpeg(path: Path, color: str = "red", size: tuple[int, int] = (64, 32)) -> Path:
    from PIL import Image

    path.parent.mkdir(parents=True, exist_ok=True)
    Image.new("RGB", size, color).save(path, "JPEG")
    return path


def _preview_scenario_app(root, tmp_path, fixture_server, *, with_images=True):
    game = tmp_path / "game"
    localization = game / "Data" / "Config" / "Localization.csv"
    localization.parent.mkdir(parents=True)
    localization.write_text(CSV_FIXTURE, encoding="utf-8")
    pois = game / "Data" / "Prefabs" / "POIs"
    pois.mkdir(parents=True)
    if with_images:
        _make_jpeg(pois / "factory_01.jpg", "red", (64, 32))
        _make_jpeg(pois / "Factory_02.JPG", "blue", (48, 48))

    world = tmp_path / "saves" / "server1" / "World"
    world.mkdir(parents=True)
    (world / "prefabs.xml").write_text(
        "<prefabs>"
        '<decoration name="factory_01" position="100,0,100" />'
        '<decoration name="factory_02" position="200,0,200" />'
        "</prefabs>",
        encoding="utf-8",
    )
    (world / "zones.json").write_text(
        json.dumps(
            [
                {
                    "Name": "Rostock",
                    "Active": True,
                    "Corner1": {"x": 1404, "y": 0, "z": 4707},
                    "Corner2": {"x": 2143, "y": 0, "z": 4022},
                }
            ]
        ),
        encoding="utf-8",
    )
    (world / "spawnpoints.xml").write_text(
        '<spawnpoints><spawnpoint position="0,0,0" /></spawnpoints>', encoding="utf-8"
    )
    shutil.copy(fixture_server / "World" / "biomes.png", world / "biomes.png")
    shutil.copy(fixture_server / "World" / "map_info.xml", world / "map_info.xml")

    clear_localization_cache()
    clear_preview_cache()
    instance = PoiFinderApp(root, tmp_path / "saves", localization)
    _select_first_server(instance)
    return instance


def _select_row(instance, name: str) -> None:
    index = next(i for i, record in enumerate(instance.filtered) if record.name == name)
    iid = str(index)
    instance.results.selection_set(iid)
    instance.on_row_select()
    return instance.filtered[index]


def test_preview_shown_for_selected_prefab_and_replaced(root, tmp_path, fixture_server):
    instance = _preview_scenario_app(root, tmp_path, fixture_server)
    panel = instance.map_panel
    assert panel.preview_image is None
    assert panel.preview.cget("text") == NO_PREVIEW_MESSAGE

    _select_row(instance, "factory_01")
    first = panel.preview_image
    assert first is not None
    assert panel.preview.cget("text") == ""
    assert (first.width(), first.height()) == (64, 32)
    assert max(first.width(), first.height()) <= PREVIEW_MAX_SIZE

    _select_row(instance, "factory_02")  # uppercase .JPG on disk
    assert panel.preview_image is not None
    assert panel.preview_image is not first
    assert panel.preview.cget("text") == ""


def test_preview_clears_for_missing_corrupt_and_non_prefab(root, tmp_path, fixture_server):
    instance = _preview_scenario_app(root, tmp_path, fixture_server)
    panel = instance.map_panel
    _select_row(instance, "factory_01")
    assert panel.preview_image is not None

    _select_row(instance, "Rostock")
    assert panel.preview_image is None
    assert panel.preview.cget("text") == NO_PREVIEW_MESSAGE
    _select_row(instance, "spawnpoint")
    assert panel.preview_image is None

    _select_row(instance, "factory_01")
    (tmp_path / "game" / "Data" / "Prefabs" / "POIs" / "factory_01.jpg").write_bytes(b"bad jpeg")
    instance._render_map()
    assert panel.preview_image is None
    assert panel.preview.cget("text") == NO_PREVIEW_MESSAGE
    assert instance.filtered

    no_game = _preview_scenario_app(root, tmp_path / "nogame", fixture_server, with_images=False)
    _select_row(no_game, "factory_01")
    assert no_game.map_panel.preview_image is None


def test_preview_clears_when_filter_or_server_removes_selection(root, tmp_path, fixture_server):
    instance = _preview_scenario_app(root, tmp_path, fixture_server)
    _select_row(instance, "factory_01")
    assert instance.map_panel.preview_image is not None

    instance.search_var.set("factory_02")
    assert instance.selected is None
    assert instance.map_panel.preview_image is None
    assert instance.map_panel.preview.cget("text") == NO_PREVIEW_MESSAGE

    _select_row(instance, "factory_02")
    assert instance.map_panel.preview_image is not None
    instance.set_saves_root(tmp_path / "empty-saves")
    assert instance.selected is None
    assert instance.map_panel.preview_image is None


def _marker_styles(canvas):
    return [
        (canvas.itemcget(i, "outline"), int(float(canvas.itemcget(i, "width"))))
        for i in _canvas_items(canvas, "oval")
    ]


def test_selected_unchecked_row_has_distinct_outline_in_addition_to_checked(
    root, tmp_path, fixture_server
):
    instance = _preview_scenario_app(root, tmp_path, fixture_server)
    instance.search_var.set("factory")
    checked_record = _select_row(instance, "factory_02")
    instance.toggle_check(checked_record)
    instance.results.selection_remove(instance.results.selection()[0])
    instance.on_row_select()

    canvas = instance.map_panel.canvas
    assert len(_canvas_items(canvas, "oval")) == 1
    assert _marker_styles(canvas) == [("black", 1)]

    selected_record = _select_row(instance, "factory_01")
    assert selected_record not in instance.checked
    assert len(_marker_styles(canvas)) == 2
    assert (SELECTED_OUTLINE, SELECTED_OUTLINE_WIDTH) in _marker_styles(canvas)
    assert ("black", 1) in _marker_styles(canvas)
    assert len(_canvas_items(canvas, "text")) == 2
    assert SELECTED_OUTLINE in LEGEND_TEXT

    instance.results.selection_remove(instance.results.selection()[0])
    instance.on_row_select()
    assert len(_marker_styles(canvas)) == 1
    assert ("black", 1) in _marker_styles(canvas)


def test_selected_checked_row_not_duplicated_and_city_highlight(root, tmp_path, fixture_server):
    instance = _preview_scenario_app(root, tmp_path, fixture_server)
    instance.search_var.set("factory_01")
    record = _select_row(instance, "factory_01")
    instance.toggle_check(record)
    canvas = instance.map_panel.canvas
    assert len(_marker_styles(canvas)) == 1
    assert _marker_styles(canvas) == [(SELECTED_OUTLINE, SELECTED_OUTLINE_WIDTH)]
    assert len(_canvas_items(canvas, "text")) == 1

    instance.results.selection_remove(instance.results.selection()[0])
    instance.on_row_select()
    assert _marker_styles(canvas) == [("black", 1)]

    instance.search_var.set("rostock")
    city = _select_row(instance, "Rostock")
    assert city not in instance.checked
    rects = _canvas_items(canvas, "rectangle")
    assert len(rects) == 1
    assert canvas.itemcget(rects[0], "outline") == SELECTED_OUTLINE
    assert int(float(canvas.itemcget(rects[0], "width"))) == SELECTED_OUTLINE_WIDTH
    assert _marker_styles(canvas) == [(SELECTED_OUTLINE, SELECTED_OUTLINE_WIDTH)]
    assert _label_texts(canvas) == ["Rostock"]

    instance.toggle_check(city)
    assert len(_canvas_items(canvas, "rectangle")) == 1
    assert len(_canvas_items(canvas, "oval")) == 1
    assert _label_texts(canvas) == ["Rostock"]
