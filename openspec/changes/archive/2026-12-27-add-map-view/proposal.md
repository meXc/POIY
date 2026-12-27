# Proposal

## Why

The POI Finder currently shows POI positions only as `x,y,z` text; players cannot see where selected POIs sit on the world map relative to each other. Every server save contains a `World/biomes.png` map and `World/map_info.xml` with `HeightMapSize` (the total world size in x,z), which is exactly what's needed to place POI markers correctly on the map.

## What Changes

- Add a map panel on the right side of the GUI, next to the results table, rendering the selected server's `World/biomes.png`.
- Use `HeightMapSize` (x,z) from `World/map_info.xml` as the world extent, so a POI at world `(x, z)` is drawn at the matching pixel position on the scaled image.
- Add a per-row checkbox in the results table so the user can multiselect any combination of POIs.
- Draw only the checked POIs on the map; unchecking removes the marker; markers are color-coded per category (prefab/city/spawn).
- When a server has no `biomes.png` or no usable `map_info.xml`, the map panel shows a clear message and the rest of the app keeps working.

No breaking changes: existing search, filter, copy, and export behavior is unchanged; export and CSV content stay as they are.

## Capabilities

### New Capabilities

- `map-view`: rendering the biomes map for the selected server, reading `HeightMapSize` from `map_info.xml`, converting POI world coordinates to map pixels, and drawing markers only for the elements the user selected.

### Modified Capabilities

- `poi-search-ui`: per-row checkboxes in the results table for multiselect (new requirement — the checkboxes drive which POIs appear on the map).

## Impact

- `packages/poi-core`: new `map_info.xml` reader (HeightMapSize parsing) in `poi_core` (e.g. `world_map.py`).
- `packages/poi-finder`: `app.py` gains the map panel (Tkinter Canvas + PhotoImage) and a checkbox column in the results tree.
- No new third-party dependencies: Tk >= 8.6 `tkinter.PhotoImage` reads PNG natively; scaling uses `subsample`/Canvas coordinates.
- PyInstaller build is unaffected (entry point unchanged; Tk/PIL data files already collected).
- Read-only guarantee unchanged: biomes.png and map_info.xml are only read.
