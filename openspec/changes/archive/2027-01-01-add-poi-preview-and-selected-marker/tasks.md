# Tasks

## 1. Dependency setup

- [x] 1.1 Add `pillow` to `packages/poi-finder/pyproject.toml`, refresh `uv.lock` with `uv lock`, and verify `uv sync --all-packages` plus `uv run python -c "import PIL, PIL.ImageTk"` succeed

## 2. Core preview resolution

- [x] 2.1 Add `packages/poi-core/src/poi_core/previews.py` with `lookup_preview(prefab_name, prefabs_dir)` that resolves `<game>/Data/Prefabs/POIs/<name>.jpg` case-insensitively using `default_prefabs_dir`, lazily indexing stems and reading only; verify with `packages/poi-core/tests/test_previews.py` covering exact match, case-insensitive match, missing directory/file, and no writes to the game folder (`uv run pytest packages/poi-core/tests/test_previews.py`)

## 3. Map panel preview and selected highlight

- [x] 3.1 Add the bounded preview area below the map legend in `MapPanel` with `set_preview(path)` decoding `.jpg` via Pillow (`ImageTk.PhotoImage`, aspect ratio preserved, no upscaling), clearing previous images on server change, and showing a "no preview" state on missing/corrupt files or missing Pillow; verify with GUI tests using a generated JPEG fixture for display, replacement on selection change, clearing, corruption, and non-prefab rows (`uv run pytest packages/poi-finder/tests/test_app.py -k preview`)
- [x] 3.2 Extend `MapPanel.render(..., selected=None)` to include the selected record in addition to checked records, draw its marker (and city zone rectangle) with a distinct highlight outline/width and slightly larger radius while keeping category fill colors, draw exactly one label per record, and update the legend text; verify with GUI tests asserting outline/coords for checked-only, selected-unchecked, and checked-and-selected rows (`uv run pytest packages/poi-finder/tests/test_app.py -k selected`)

## 4. App selection wiring

- [x] 4.1 Add `self.selected` tracking in `PoiFinderApp`, bind `<<TreeviewSelect>>` on the results table, sync the selected record (and Treeview selection) after `_populate_results`, clear selection and preview on `set_saves_root`/`on_server_select`, and pass `selected` plus the resolved preview path into `_render_map`; verify with GUI tests covering selection updates, refilter hiding the selection, server switch, and unchanged behavior of existing checkbox/marker tests (`uv run pytest`)

## 5. Documentation and integration checks

- [x] 5.1 Update `README.md` to describe the selected-row preview below the map and the distinct selected marker outline; verify the documented behavior matches the implemented GUI
- [x] 5.2 Run `uv run pytest` and `uv run black --check .` and verify the full suite and formatting checks pass
- [x] 5.3 Rebuild the packaged executable with `build.ps1` and verify Pillow is bundled and the executable launches without missing-module errors
