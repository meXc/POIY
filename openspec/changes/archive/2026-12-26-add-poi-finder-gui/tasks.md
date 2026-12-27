# Tasks

## 1. uv workspace scaffold

- [x] 1.1 Create root `pyproject.toml` with `[tool.uv.workspace]` (members `packages/poi-core`, `packages/poi-finder`), a `dev` group with `pytest` and `black`, and black config; verify `uv sync` succeeds.
- [x] 1.2 Create `packages/poi-core` (pyproject + `src/poi_core/` with the frozen `PoiRecord` dataclass) and `packages/poi-finder` (pyproject, workspace dependency on `poi-core`, console script `poi-finder`); verify `uv run python -c "import poi_core"` succeeds and `uv run black --check .` passes on the scaffold.

## 2. Server discovery (save-discovery)

- [x] 2.1 Implement saves-root scanning of immediate subfolders that contain a `World` subfolder with `prefabs.xml`, `zones.json`, or `spawnpoints.xml`, ignoring others and tolerating a missing/empty root; verify with pytest using the `example/SavesLocal` fixture plus empty and non-save folders.
- [x] 2.2 Implement labels from `hosts.txt` and `RemoteWorldInfo.xml` with folder-name fallback; verify pytest covers full label, missing `hosts.txt`, and missing/malformed `RemoteWorldInfo.xml`.
- [x] 2.3 Implement default root `%APPDATA%\7DaysToDie\Saves` from `os.environ` with a runtime root override; verify pytest against the fixture root and one test that the default resolves to the appdata path on Windows.

## 3. POI indexing (poi-indexing)

- [x] 3.1 Implement `prefabs.xml` parsing into `PoiRecord`s (name, x, y, z, rotation, category `prefab`); verify pytest asserts fixture prefab count and spot-check record `army_camp_07` at (3177, 31, 3648).
- [x] 3.2 Implement `zones.json` parsing (skip `Active: false`, position = corner midpoint, category `city`); verify pytest asserts fixture city names ("Rostock", "Hamburg") with correct midpoint coordinates and an inactive-zone skip test.
- [x] 3.3 Implement `spawnpoints.xml` parsing (category `spawn`); verify pytest on the fixture spawnpoint list.
- [x] 3.4 Implement per-server index cache keyed by per-file `(mtime_ns, size)` fingerprints; verify pytest: unchanged files reuse the cache (no re-parse), touching `prefabs.xml` rebuilds it.
- [x] 3.5 Implement per-file error tolerance: parse what can be parsed, report skipped files with a reason; verify pytest with a missing `prefabs.xml` and a malformed `zones.json` (other files still indexed).

## 4. GUI (poi-search-ui)

- [x] 4.1 Build the Tkinter main window: server list (labels per group 2), POI count for the selected server, empty-root message; verify by running `uv run poi-finder --root example/SavesLocal` and observing the server listed with address `157.90.181.56:26928`.
- [x] 4.2 Implement search-as-you-type (case-insensitive substring on name) and category checkboxes, results in a `Treeview` (name, category, x, y, z); verify with headless pytest on the filter logic (e.g. "army" matches `army_camp_07`; "city"+"ham" yields only "Hamburg") and the same search live in the app.
- [x] 4.3 Implement copy-coordinate: right-click/keyboard copy on a result row writes `x,y,z` (2-decimal rounding) to the clipboard; verify pytest on the formatting helper and a smoke check that copying `army_camp_07` puts `3177,31,3648` on the clipboard.
- [x] 4.4 Implement CSV export of the visible filtered rows (columns `name,category,x,y,z`) via the save dialog, with a nothing-to-export guard; verify pytest writes a CSV in a temp dir with correct rows and refuses an empty export, plus one smoke export from the GUI.

## 5. Integration

- [x] 5.1 Run the app against the full fixture end to end: select server, search "army", filter to city "Hamburg", copy a coordinate, export CSV; verify `uv run pytest` passes fully and `uv run black --check .` is clean.
- [x] 5.2 Write `README.md` (workspace layout, `uv sync`, `uv run poi-finder`, fixture usage, test/format commands); verify the documented commands run as written.

## Workflow follow-up

- Archive the change after implementation review requirements are satisfied.
- Verify the archived result (`openspec validate` + status).
