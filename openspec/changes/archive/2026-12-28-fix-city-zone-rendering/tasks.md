# Tasks

## 1. Zone corner data (poi-core)

- [x] 1.1 Add optional `corner1`/`corner2` fields (tuples, default `None`) to `PoiRecord` in `packages/poi-core/src/poi_core/__init__.py` and verify `PoiRecord` stays hashable (a checked `set` test passes)
- [x] 1.2 Store the raw `Corner1`/`Corner2` tuples on city records in `parse_zones` (`packages/poi-core/src/poi_core/parsers.py`) and verify with tests in `packages/poi-core/tests/test_parsers.py`: corners stored for a zone, prefab/spawn records have `None` corners

## 2. Map rendering (map_view)

- [x] 2.1 In `MapPanel.render` (`packages/poi-finder/src/poi_finder/map_view.py`), draw a `create_rectangle` outline for checked city records with corners, mapping both corners with `map_pixel` + scale/offset, tagged `"marker"`, minimum 2 px size, and verify with canvas-content tests (rectangle present on check, gone on uncheck)
- [x] 2.2 Add `create_text` name labels next to every checked marker (offset ~6 px, small font, tagged `"marker"`), taking display names as a `record → name` argument, and verify with tests: label present for prefab and city, removed on uncheck

## 3. App wiring (poi-finder)

- [x] 3.1 Pass display names (localized via `poi_finder.filtering.display_name`) from `PoiFinderApp._render_map` into `MapPanel.render` and verify a test that a localized label is used when localization is loaded
- [x] 3.2 Verify the city center table behavior (spec codification): a test in `packages/poi-finder/tests` asserting a city row shows the zone-center x,y,z (e.g. Rostock corners (1404,0,4707)/(2143,0,4022) → 1773.5, 0, 4364.5)

## 4. Integration check

- [x] 4.1 Run the full test suite (`pytest`) for `packages/poi-core` and `packages/poi-finder` and confirm all pass
- [x] 4.2 Launch the GUI against the example root (`example/SavesLocal/91E3E5D969F86844BDFB8BFC950A350E`), check a city: rectangle outlines the zone, center marker inside, name label next to it; check other POIs: dots with name labels; uncheck clears everything

## Workflow follow-up

- Archive the change after implementation is verified and review requirements are satisfied.
