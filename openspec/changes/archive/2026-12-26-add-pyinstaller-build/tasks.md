# Tasks

## 1. Build tooling

- [x] 1.1 Add `pyinstaller` to the root `pyproject.toml` dev dependency group and verify `uv sync` succeeds
- [x] 1.2 Create `build.ps1` at the repo root running `uv run pyinstaller --onefile --name POIFinder --noconfirm --distpath dist` with `--paths packages/poi-finder/src --paths packages/poi-core/src --hidden-import poi_core` (needed: PyInstaller does not follow uv editable workspace installs) and verify a clean run produces exactly one `dist/POIFinder.exe`

## 2. Packaged behavior verification

- [x] 2.1 Smoke-run `dist/POIFinder.exe --root example/SavesLocal --list` and verify it prints the fixture server and exits successfully, matching the source `main()` smoke test behavior
- [x] 2.2 Launch `dist/POIFinder.exe --root example/SavesLocal` and verify the GUI starts with the server listed and the localization flow runs (default path check, prompt when missing), read-only access unchanged

## 3. Integration check

- [x] 3.1 Run full pytest suite, `black .`, and `uv sync`, and verify the source workflow is unchanged by the added tooling

## Workflow follow-up

- Archive the change (with spec sync) after implementation passes review.
