# Tasks

## 1. HeightMapSize reader (poi_core)

- [x] 1.1 Add `poi_core/world_map.py` with `read_heightmap_size(server_dir)` parsing `MapInfo/property[@name="HeightMapSize"]` to `(x, z)`, returning `None` on missing file, missing property, non-numeric, or non-positive values; verify with unit tests in `packages/poi-core/tests/test_world_map.py` using the example fixture (`10240,10240`) plus missing/malformed fixtures.
- [x] 1.2 Verify `build_index` behavior is unchanged (full poi-core test suite passes).

## 2. Checkbox multiselect in results (poi-finder)

- [x] 2.1 Add the checkbox column (`☐`/`☑` as first tree column) with `<Button-1>` toggle on that column only, row selection untouched; verify in `packages/poi-finder/tests/test_app.py` that clicking toggles, multiple rows can be checked, and right-click copy/Ctrl-C still work.
- [x] 2.2 Track checked records as a hashable set; drop checked records not in `filtered` on refilter, clear all checks on server switch, add a Clear-all button; verify with tests for the search-narrows scenario and clear-all clearing the selection.
- [x] 2.3 Accept the `#1` column identifier in the checkbox click handler (Tk versions that report the first column positionally) and add a space-key toggle for the selected row; verify with tests for clicks on `#sel`/`#1`, clicks on other columns not toggling, and space toggling the selected row.

## 3. Map panel (poi-finder)

- [x] 3.1 Add the side map panel: Canvas at fixed 512×512, load `World/biomes.png` via `tkinter.PhotoImage`, `subsample` to fit, show a "no map available" message when the file is missing or PNG load fails; verify in tests that selecting the example server shows the image and a server without biomes.png shows the message.
- [x] 3.2 Implement center-origin pixel mapping `px = (x + mapsize_x/2) / mapsize_x * width`, `py = (z + mapsize_z/2) / mapsize_z * height` scaled by the displayed factor, and full-marker-repaint on check/uncheck/refilter/server switch with category colors (prefab red, city blue, spawn green) plus a legend; verify with a mapping unit test — `(0, 0)` maps to the map center and a known POI (x = 3177 on the 10240 fixture maps to (3177 + 5120)/10240 · width) maps to expected canvas pixels — and tests that checking draws one marker, unchecking removes it, and filtered-out checked POIs are not drawn.
- [x] 3.3 Show the "positions cannot be placed" message and draw no markers when `read_heightmap_size` returns `None`; verify with a test on a server folder lacking map_info.xml.

## 4. Integration

- [x] 4.1 Run the full test suite (poi-core + poi-finder) and verify everything passes.
- [x] 4.2 Launch the app against `example/SavesLocal`, select the fixture server, search a POI, check it, and verify visually that the marker lands on the corresponding biome area of the map; verify read-only behavior (no files under the example root are written).

## Workflow follow-up

- Archive the change after the project's review requirements are satisfied.
