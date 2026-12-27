# Proposal

## Why

The POI Finder currently runs only from the uv workspace (`uv run poi-finder`), which requires Python 3.13, uv, and the workspace on every machine. Players want to share and run the tool as a single `POIFinder.exe` that works on any Windows machine without installing Python.

## What Changes

- Add PyInstaller as a dev-group dependency and a reproducible build script that produces a **one-file** Windows executable (`POIFinder.exe`) from the existing `poi_finder.app.main()` entry point.
- The executable preserves the app's observable behavior: `--root` and `--localization` flags, the startup localization prompt (default Steam path, "Please select 7D2D config data path", cancel → disabled message), GUI, `--list` smoke mode.
- The workspace, tests, and `uv run` workflow stay unchanged; the build is additive tooling.

## Capabilities

### New Capabilities

- `app-packaging`: building and running the application as a self-contained single-file Windows executable, including CLI flag and startup-prompt behavior of the packaged exe.

### Modified Capabilities

- (none — no existing requirement changes; the app behavior itself is unchanged)

## Impact

- `pyproject.toml`: `pyinstaller` added to the `dev` dependency group.
- New build script at repo root (`build.ps1` invoking PyInstaller with fixed flags).
- No changes to `poi_core`/`poi_finder` package code; `app.py` already has an `if __name__ == "__main__":` guard usable as entry point.
- Risks: one-file startup is slower (~seconds); tkinter must be bundled (PyInstaller auto-detects); antivirus may flag one-file exes.
