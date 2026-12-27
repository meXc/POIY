# Design

## Context

The app is a Tkinter GUI (`packages/poi-finder/src/poi_finder/app.py`) with a server list on the left and search + results on the right; POI records carry world `x, y, z`. Each server save has `World/biomes.png` (the fixture is 1280×1280) and `World/map_info.xml` with `HeightMapSize` as `value="10240,10240"` — the full world size in x,z blocks, with world (0,0) at the map center (±5120 on a 10240 map). Python 3.13 ships Tk 8.6, whose `tkinter.PhotoImage` reads PNG natively, and PyInstaller already collects the Tk/PIL data needed, so no new dependencies are required.

## Goals / Non-Goals

**Goals:**
- Place checked POIs on the map at mathematically correct pixel positions derived from HeightMapSize.
- Keep map state consistent with filtering: only visible, checked POIs are drawn.
- Degrade gracefully per server (missing image, missing/unusable map_info.xml).

**Non-Goals:**
- Zoom, pan, ruler, and map click-to-locate a POI.
- Drawing terrain/biome overlays beyond biomes.png, and export of map images.
- Persisting checked selections between sessions.

## Decisions

- **`poi_core/world_map.py` for HeightMapSize**: parse `MapInfo/property[@name="HeightMapSize"]` with `xml.etree.ElementTree`, split the `"x,z"` value, return `(x, z)` or `None` on missing file, missing property, or non-positive/non-numeric values. Kept in `poi_core` because it is save-file parsing, same as `discovery.py`; unit-testable without a GUI.
- **Checkbox column as Treeview text, not widgets**: `ttk.Treeview` cannot embed `Checkbutton` widgets per row. Decision: first column shows `☐` / `☑`, a `<Button-1>` handler toggles the box when the click lands on that column, otherwise row selection works as today. Alternative considered: a separate `Checkbutton` grid above the table — rejected because it duplicates the row list and breaks on refilter.
- **Selection state keyed by record**: a `set` of checked records (frozen dataclass, hashable). On every refilter, checked records not in `filtered` are dropped (matching the spec scenario). Server switch clears all checks.
- **Marker redraw = full repaint**: on any change (check, uncheck, refilter, server switch), delete all marker items on the canvas and draw markers for `checked ∩ filtered` — simple, keeps map and table in sync with no incremental bookkeeping.
- **Pixel mapping (center origin)**: world (0,0) is the center of biomes.png; negative x = west, positive x = east, negative z = north, positive z = south, so on a 10240 map coordinates run ±5120. Mapping: `px = (x + heightmap_x/2) / heightmap_x * image_width`, `py = (z + heightmap_z/2) / heightmap_z * image_height`, then scale by the displayed factor. Example: x = 3177 on a 10240 map → pixel (3177 + 5120) / 10240 · width.
- **Fixed panel size with `subsample`**: display canvas fixed at 512×512; load the PhotoImage and `subsample` by `image_width // 512` (e.g. 1280 → 2 → 640, canvas centered). Marker coordinates multiply by the same scale. Alternative (Pillow resizing) rejected: adds a runtime dependency for no gain here.
- **Category colors**: prefab = red, city = blue, spawn = green markers (small filled ovals with black outline); a legend line under the canvas explains them.

## Risks / Trade-offs

- [Tk builds older than 8.6 cannot read PNG] → project pins Python 3.13 (Tk ≥ 8.6); on load failure show the same "no map available" message as the missing-file path.
- [Large maps subsample to 640, not exactly 512] → accepted: panel centers the image; exact fit is not required for correct placement.
- [z axis direction on the image] → user-confirmed convention: negative z = north at the top of biomes.png, positive z = south downward; verify against the fixture and a known POI during implementation, flip `py` if the fixture contradicts it.
- [Click-to-toggle vs. row selection interaction] → toggling only on the checkbox column keeps right-click copy and Ctrl-C working unchanged.
