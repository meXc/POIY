# Proposal

## Why

The map draws the Z axis flipped: the game defines +Z as North and −Z as South, and biomes.png has North at the top, but `map_pixel` currently maps +Z downward, so markers sit mirrored north–south on the map. Users also can't read a POI's position in the in-game compass notation they use when teleporting.

## What Changes

- Fix the world-to-pixel mapping so +Z (North) appears at the top of the map image: pixel row = `(Z/2 − z) / Z * image_height`; the X axis (−West, +East) stays as is.
- Add an in-game coordinates column to the results table showing `E/W <x> - N/S <z>`, e.g. x=300, z=400 renders `E 300 - N 400`; negatives render `W`/`S` with absolute values (assumption: 0 renders as `E`/`N`).
- The CSV export columns stay unchanged (assumption: the new column is table-only).

## Capabilities

### New Capabilities

- None.

### Modified Capabilities

- `map-view`: the coordinate-to-pixel mapping requirement changes — the Z axis must map North to the top of the image.
- `poi-search-ui`: results table gains an in-game coordinates column (`E/W x - N/S z`).

## Impact

- `packages/poi-finder/src/poi_finder/map_view.py`: `map_pixel` z formula.
- `packages/poi-finder/tests/test_map_view.py`: z expectations updated (center stays, corners mirror).
- `packages/poi-finder/src/poi_finder/app.py`: results Treeview columns and row values gain the coordinates column.
- No changes to parsing, indexing, caching, CSV export, copy-to-clipboard, or `poi-core`.
