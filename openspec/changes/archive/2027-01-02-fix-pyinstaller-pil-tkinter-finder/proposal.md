# Proposal

## Why

Selecting a server in the standalone PyInstaller build (`uv run pyinstaller POIFinder.spec`, and likewise the `build.ps1` one-file build) crashes with `ModuleNotFoundError: No module named 'PIL._tkinter_finder'` inside `PIL.ImageTk.PhotoImage`. PyInstaller bundles `PIL._imagingtk` but omits the pure-Python `PIL._tkinter_finder` module that it imports when initializing the Tk image hook, so both `biomes.png` map rendering and selected-prefab `.jpg` previews fail in the packaged executable even though they work from source.

## What Changes

- Add `PIL._tkinter_finder` (and `PIL.ImageTk` explicitly) as hidden imports in `POIFinder.spec` and in `build.ps1`, keeping both build entry points consistent.
- Add an explicit packaged-image-rendering requirement to `app-packaging` and verify the frozen executable renders the server map and prefab previews without Tkinter/Pillow import errors.
- Add a regression check that both build definitions declare the required Pillow/Tk hidden imports, so future build edits cannot silently drop them.

## Capabilities

### New Capabilities

- (none)

### Modified Capabilities

- `app-packaging`: add a requirement that the packaged executable bundles Pillow's Tkinter bridge so server map (`biomes.png`) and prefab preview (`.jpg`) rendering work without missing-module errors.

## Impact

- `POIFinder.spec`: `hiddenimports` extended with `PIL._tkinter_finder` and `PIL.ImageTk`.
- `build.ps1`: matching `--hidden-import` flags added to the `uv run pyinstaller` command.
- `openspec/specs/app-packaging/spec.md`: new requirement and scenarios for packaged image rendering.
- Tests: regression coverage for the build configuration's hidden imports plus a frozen-executable smoke check.
- No changes to application runtime code, dependencies, `uv.lock`, or save/game file access.
