"""Headless tests for filter logic, coordinate format, and CSV export."""

import csv
from pathlib import Path

import pytest

from poi_core import PoiRecord
from poi_core.index import build_index, clear_cache
from poi_finder.coordinates import format_coord
from poi_finder.export import write_csv
from poi_finder.filtering import display_name, filter_records

FIXTURE_ROOT = Path(__file__).resolve().parents[3] / "example" / "SavesLocal"
FIXTURE_SERVER = FIXTURE_ROOT / "91E3E5D969F86844BDFB8BFC950A350E"


@pytest.fixture(autouse=True)
def _clean_cache():
    clear_cache()
    yield
    clear_cache()


@pytest.fixture(scope="module")
def fixture_records():
    return build_index(FIXTURE_SERVER).records


def test_army_search_matches_prefabs(fixture_records):
    matches = filter_records(fixture_records, "army", ("prefab", "city", "spawn"))
    assert matches
    army_camp = [r for r in matches if r.name == "army_camp_07"]
    assert army_camp
    assert all("army" in r.name.lower() for r in matches)


def test_city_and_ham_yields_only_hamburg(fixture_records):
    matches = filter_records(fixture_records, "ham", ("city",))
    assert [r.name for r in matches] == ["Hamburg"]


def test_case_insensitive(fixture_records):
    lower = filter_records(fixture_records, "rostock", ("city",))
    mixed = filter_records(fixture_records, "ROSTOCK", ("city",))
    assert [r.name for r in lower] == [r.name for r in mixed] == ["Rostock"]


def test_no_matches_returns_empty(fixture_records):
    assert filter_records(fixture_records, "zzqqxx", ("prefab", "city", "spawn")) == []


def test_localized_name_match():
    records = [PoiRecord("army_camp_07", "prefab", 1, 2, 3)]
    localization = {"army_camp_07": "Desert Fort"}
    assert filter_records(records, "fort", ("prefab",), localization) == records


def test_localized_off_matches_raw_only():
    records = [PoiRecord("army_camp_07", "prefab", 1, 2, 3)]
    assert filter_records(records, "fort", ("prefab",), None) == []
    assert filter_records(records, "army", ("prefab",), None) == records


def test_display_name_localized_and_raw():
    record = PoiRecord("army_camp_07", "prefab", 1, 2, 3)
    assert display_name(record, {"army_camp_07": "Army Camp"}) == "Army Camp"
    assert display_name(record, None) == "army_camp_07"
    assert display_name(record, {}) == "army_camp_07"


def test_allowed_prefabs_restricts_to_matching_prefabs():
    records = [
        PoiRecord("shop_01", "prefab", 1, 2, 3),
        PoiRecord("shop_02", "prefab", 4, 5, 6),
        PoiRecord("shop_01", "city", 7, 8, 9),
        PoiRecord("spawnpoint", "spawn", 10, 11, 12),
    ]
    categories = ("prefab", "city", "spawn")
    assert filter_records(records, "", categories, None, {"shop_01"}) == [records[0]]
    assert filter_records(records, "", categories, None, set()) == []
    assert filter_records(records, "", categories, None, None) == records


def test_allowed_prefabs_combines_with_localized_search_and_casing():
    records = [
        PoiRecord("shop_01", "prefab", 1, 2, 3),
        PoiRecord("shop_02", "prefab", 4, 5, 6),
    ]
    localization = {"shop_01": "Vending Hub", "shop_02": "Vending Hub"}
    matches = filter_records(records, "hub", ("prefab",), localization, {"Shop_01"})
    assert matches == [records[0]]
    assert filter_records(records, "hub", ("prefab",), localization, {"shop_02"}) == [records[1]]


def test_format_coord_army_camp():
    record = PoiRecord("army_camp_07", "prefab", 3177, 31, 3648)
    assert format_coord(record) == "3177,31,3648"


def test_format_coord_rounds_two_decimals():
    record = PoiRecord("spawnpoint", "spawn", -2865, 47.7317, -2265)
    assert format_coord(record) == "-2865,47.73,-2265"


def test_write_csv_rows(fixture_records, tmp_path):
    visible = filter_records(fixture_records, "ham", ("city",))
    out = tmp_path / "results.csv"
    write_csv(visible, out)
    rows = list(csv.reader(out.read_text(encoding="utf-8").splitlines()))
    assert rows[0] == ["name", "category", "x", "y", "z"]
    assert rows[1] == ["Hamburg", "city", "-754.0", "0.0", "3997.5"]


def test_write_csv_refuses_empty(tmp_path):
    out = tmp_path / "results.csv"
    with pytest.raises(ValueError, match="Nothing to export"):
        write_csv([], out)
    assert not out.exists()
