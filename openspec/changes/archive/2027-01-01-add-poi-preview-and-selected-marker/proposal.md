# Proposal

## Why

Users currently have to leave the app to see what a POI looks like, and the map only shows rows they have explicitly checked. The game's `Data/Prefabs/POIs` folder already contains a `.jpg` preview per prefab (for example `factory_01.jpg`), so the app can show a thumbnail for the row the user is looking at and highlight that row's position on the map without forcing an extra checkbox click.

## What Changes

- Resolve the game's `Data/Prefabs/POIs` directory using the existing game-root detection (selected `Localization.csv` path or default Steam install) and look up `<prefab_name>.jpg` for the currently selected results row.
- Show the selected prefab's preview image in a dedicated area below the world map, scaled to fit a bounded box and preserving aspect ratio; show a clear "no preview" state for non-prefab rows, missing game data, missing image files, or unreadable images.
- Track the results row selection in the app and keep it consistent when filters, servers, or the checked set change.
- Draw a marker for the selected row on the map in addition to all checked markers, using a distinct highlight outline (including the city zone rectangle for a selected city), without duplicating a marker when the selected row is also checked.
- Add `pillow` as a `poi-finder` dependency so Tk can display JPEG previews, and update packaging/tests/README accordingly.

## Capabilities

### New Capabilities
- `poi-preview`: Resolving prefab preview images from the 7D2D game data folder and displaying the selected row's thumbnail below the map, with graceful handling when no preview is available.

### Modified Capabilities
- `map-view`: Extend map elements beyond checked POIs to include the currently selected row with a distinct outline, and clarify labels and city border rectangles for the selected row.

## Impact

- `packages/poi-core`: new preview lookup helper alongside `blocks.py` game-path resolution; read-only access to game `Data/Prefabs/POIs`.
- `packages/poi-finder/src/poi_finder/app.py`: row selection tracking, `<<TreeviewSelect>>` handling, selection refresh on filter/server changes, preview wiring.
- `packages/poi-finder/src/poi_finder/map_view.py`: preview area below the map, selected-row highlight styling and legend, `render()` signature extension.
- `packages/poi-finder/pyproject.toml`, `uv.lock`, `POIFinder.spec`, `README.md`: Pillow dependency, lockfile, packaging, docs.
- Tests in `packages/poi-core/tests/` and `packages/poi-finder/tests/`; existing map-view spec requirement "Draw only selected elements" is superseded by the checked-plus-selected behavior.
