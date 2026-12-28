# Design

## Context

City zones in `zones.json` define rectangular areas with `Corner1`/`Corner2`, but `PoiRecord` (`packages/poi-core/src/poi_core/__init__.py`) stores only name, category, x, y, z, rotation — corners are used to compute the center and then dropped. `MapPanel` (`packages/poi-finder/src/poi_finder/map_view.py`) draws one dot per checked record at the mapped pixel, tagged `"marker"`, and clears with `canvas.delete("marker")` on every repaint. See proposal.md for motivation.

## Goals / Non-Goals

**Goals:**
- Zone bounds travel with the parsed record so the GUI can draw them.
- City rendering: border rectangle + center marker + name label; all checked POIs get name labels.
- Keep `PoiRecord` usable everywhere it is used today (sets, filtering, CSV export, table).

**Non-Goals:**
- No table layout change: the existing `x, y, z` columns are already the zone center; the spec delta codifies that.
- No CSV export change (export columns stay name, category, x, y, z).
- No zoom/pan, no label decluttering beyond a small font.

## Decisions

1. **Optional corner fields on `PoiRecord`** (`corner1: tuple[float,float,float] | None = None`, `corner2` likewise) instead of a separate `ZoneRecord` type. The index, filter, table, and export all treat records uniformly; two record types would complicate every consumer. Keeping the dataclass frozen preserves hashability, so `checked: set` membership keeps working. Prefab/spawn records stay point-only (`None` corners).
2. **`parse_zones` stores the raw corner tuples** from `Corner1`/`Corner2` in addition to the center it already computes. Center formula unchanged, so existing table/export behavior is untouched.
3. **Rectangle drawn via `canvas.create_rectangle` with `tags="marker"`** in `MapPanel.render`. Corners map to pixels with the existing `map_pixel` (x/z only, y ignored) plus the same scale/offset as markers. Tagging with `"marker"` means the existing `canvas.delete("marker")` full-repaint automatically removes rectangles and labels when POIs are unchecked, filtered out, or the server changes — no extra bookkeeping. Rectangle stroke uses the city color, fill left empty.
4. **Labels via `canvas.create_text`**, also tagged `"marker"`, offset ~6 px right/below the marker, small font. `MapPanel.render` gains a display-name argument (a `record → display_name` mapping, computed in `app.py` with `poi_finder.filtering.display_name` so localized names are used when loaded).
5. **Minimum visual size**: rectangles smaller than 2 px (tiny zones at map scale) render as at least a 2 px box so borders stay visible.

## Risks / Trade-offs

- [Label clutter with many checked POIs] → small font + offset; accepted trade-off, decluttering is out of scope.
- [Rectangles partially outside the map image] → Tk canvas clips automatically at the canvas edge; no special handling.
- [Hashability change in `PoiRecord`] → tuples are hashable, `PoiRecord` stays hashable in sets; tests cover checked-set behavior.
