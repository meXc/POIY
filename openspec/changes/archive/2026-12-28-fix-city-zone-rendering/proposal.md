# Proposal

## Why

City zones in `zones.json` are rectangular areas defined by `Corner1` and `Corner2`, but the map currently draws them as a single dot at the midpoint, so the user cannot see where a city actually begins and ends. Selected POIs also have no name labels on the map, making it hard to tell which dot is which.

## What Changes

- Zone (city) POI records will carry their `Corner1`/`Corner2` bounds in addition to the center position.
- When a city is checked, the map draws a rectangle outlining the zone borders (using the two corners mapped to pixels) **and** a center marker.
- Every checked POI gets its display name drawn next to its marker on the map (city labels next to the center marker, other POI labels next to their dots).
- The results table for city rows shows the center of the zone area (the existing `x, y, z` columns for cities are explicitly the zone center, computed as the midpoint of the two corners; this behavior is codified).

## Capabilities

### New Capabilities

- (none)

### Modified Capabilities

- `poi-indexing`: zone records keep the zone's `Corner1`/`Corner2` bounds alongside the center position.
- `map-view`: checked city zones draw a border rectangle plus a center marker; checked POIs show name labels next to their markers.
- `poi-search-ui`: city result rows show the zone center as their `x, y, z` position.

## Impact

- `packages/poi-core/src/poi_core/__init__.py` — `PoiRecord` gains optional corner bounds fields.
- `packages/poi-core/src/poi_core/parsers.py` — `parse_zones` stores the corners on the record.
- `packages/poi-finder/src/poi_finder/map_view.py` — rectangle and label rendering.
- `packages/poi-finder/src/poi_finder/app.py` — passes display names (localized when available) to the map panel.
- Tests in `packages/poi-core/tests` and `packages/poi-finder/tests` extended.
