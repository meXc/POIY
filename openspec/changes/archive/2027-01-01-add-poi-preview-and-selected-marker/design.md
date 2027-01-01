# Design

## Context

The GUI is a single-file Tkinter app (`packages/poi-finder/src/poi_finder/app.py`) with a side `MapPanel` (`map_view.py`) and a `poi-core` library. Game installation discovery already exists in `poi_core.blocks.default_prefabs_dir(localization_path)`, which resolves `Data/Prefabs` from the chosen `Localization.csv` or the default Steam install. `MapPanel.render()` currently repaints all `"marker"`-tagged canvas items for `checked` records; `PoiFinderApp._render_map()` is the single call point after checkbox toggles, refilters, and server changes.

Stock Tk `PhotoImage` in this project's Tcl/Tk 9.0 build cannot decode JPEG files (verified against a generated `.jpg`), so JPEG preview display needs an image decoder. See `proposal.md` for motivation and `specs/` for the behavior contract.

## Goals / Non-Goals

**Goals:**
- Show the `.jpg` preview for the selected prefab row below the map without changing the existing side-by-side layout of results and map.
- Make the selected row's map marker visually distinct from checked markers, including when the selected row is unchecked or also checked.
- Keep all game/save file access read-only and degrade gracefully when game data or preview files are missing.

**Non-Goals:**
- Downloading or generating preview images, or editing/caching preview images on disk.
- Previews for city zones or spawn points (they have no prefab `.jpg`).
- Adding preview images to CSV export or changing the block/vending features.
- Supporting image formats other than `.jpg` for prefab previews.

## Decisions

### 1. Preview path resolution in `poi-core`
Add `packages/poi-core/src/poi_core/previews.py` with `lookup_preview(prefab_name: str, prefabs_dir: Path | None) -> Path | None`:
- Uses `Data/Prefabs/POIs/<prefab_name>.jpg` under `default_prefabs_dir(localization_path)`, resolved via the same game-root logic as `blocks.py`.
- Fast path: exact filename, then `<prefab_name>.lower() + ".jpg"`; fallback: a lazily built, case-insensitive `{stem.lower(): path}` index of `*.jpg` in `POIs/`, so `Factory_01.JPG` matches `factory_01`. The index is cached per `prefabs_dir` and refreshed when the localization path changes; no writes to the game directory.
- Preview lookup is lazy on selection (not at app startup) to avoid scanning the POIs folder unnecessarily.

Alternatives considered: recursive `.jpg` search under all of `Data/Prefabs` (rejected: `POIs` is where the game stores POI previews and recursion adds latency) and per-selection `iterdir()` (rejected: repeated directory scans while clicking through rows).

### 2. JPEG decoding with Pillow
Add `pillow` to `packages/poi-finder/pyproject.toml` and refresh `uv.lock` (`uv lock`). `MapPanel` decodes the JPEG via `PIL.Image.open` + `ImageTk.PhotoImage`, holding a reference on the panel to prevent Tk from losing the image. Import Pillow lazily inside the preview loader and catch `ImportError`, `OSError`, and `UnidentifiedImageError` to show the "no preview" state rather than crashing.

Alternatives considered: adding a Tk JPEG codec (not available in this build) or pre-converting to PNG (adds files/caching and still needs a decoder). PyInstaller's Pillow hook handles bundling; verify the frozen build in tasks.

### 3. Preview area below the map
Extend `MapPanel` with a preview label below the legend, inside the existing map frame (which already packs `side="left", fill="y"`). Display the image fitted into a fixed maximum box (e.g. 256×256 px) with aspect ratio preserved and without upscaling small images. `MapPanel.set_preview(path: Path | None)` clears the previous image and either shows the fitted thumbnail or a clear `"no preview"` message; clear it on server change. The map canvas size and coordinate mapping stay unchanged so existing marker geometry tests remain valid.

### 4. Selection state in `PoiFinderApp`
- Add `self.selected: PoiRecord | None`, bound to `self.results` `<<TreeviewSelect>>` via `on_row_select()`.
- After `_populate_results()` (which recreates row iids), `_sync_selection()` keeps the selected record if it is still in `self.filtered` and re-selects its row, otherwise sets `self.selected = None`.
- `set_saves_root()` and `on_server_select()` clear `self.selected` and preview.
- `_render_map()` passes `selected=self.selected` to `MapPanel.render()` and updates the preview from the selected record (only prefab category gets a path lookup; other categories clear it). Right-click already calls `selection_set()`, so it naturally triggers the same flow.

Because tests construct `PoiFinderApp` without selecting rows, default `selected=None` preserves existing marker-count assertions.

### 5. Selected-row highlight on the map
Change `MapPanel.render(records, checked, names=None, selected=None)` to iterate over `checked | ({selected} if selected in records else set())`:
- Draw one marker (oval) and one label per record in that union.
- For the selected record, use a distinct highlight outline (e.g. `"yellow"`, `width=3`, slightly larger radius) instead of the normal `"black"` outline, while keeping the category fill color; for all other checked records keep the existing outline and radius.
- For city zones, draw the corner rectangle with the same highlight outline/width when the record is selected.
- Update `LEGEND_TEXT` to mention the selected-row outline.
- When the map image or world size is missing, `render()` still returns without drawing markers, matching existing behavior.

Alternatives considered: drawing a second overlay marker on top of checked markers (rejected: duplicates canvas items and complicates label/count behavior).

## Risks / Trade-offs

- [Risk] Pillow increases install size and PyInstaller bundle size → Mitigation: lazy import and graceful fallback if unavailable; check frozen build during apply.
- [Risk] Case-insensitive stem index can go stale if game files change mid-session → Mitigation: lazy build on first selection and rebuild when the localization/game path changes; read-only.
- [Risk] `.jpg` files missing or corrupt for some prefabs → Mitigation: catch decode/read errors and show the neutral "no preview" state.
- [Risk] Highlight outline hard to see on some biomes → Mitigation: bright outline with increased width and slightly larger radius, plus legend text.
- [Risk] Right-click or refilter could leave stale preview/selection → Mitigation: centralize selection sync in `_populate_results()` and clear on server/root changes.

## Migration Plan

1. Add `pillow` dependency and update `uv.lock`; run `uv sync --all-packages`.
2. Implement preview lookup, panel selection/preview wiring, and selected highlight.
3. Add core and GUI tests (including generated JPEG fixtures, missing/corrupt image, and selected/checked marker states); run `uv run pytest` and `uv run black --check .`.
4. Rebuild the packaged executable (`build.ps1` / `POIFinder.spec`) and update `README.md` with the new behavior.

Rollback: revert the change files and `uv.lock`, then re-sync; game and save data are never modified, so no data migration is needed.

## Open Questions

None.
