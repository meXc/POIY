# Design

## Context

See proposal.md – Why. Current state: uv workspace with `packages/poi-core` and `packages/poi-finder`; the GUI app is `poi_finder/app.py` with `main(argv)` and an `if __name__ == "__main__":` guard, flags `--root`, `--localization`, `--list`. `poi_core` is installed into the workspace venv, so any tool that runs from the venv sees both packages.

## Goals / Non-Goals

**Goals:**
- One-file `POIFinder.exe` from a single reproducible command, committed as a script.
- Packaged app behaves identically to source (flags, prompt, GUI, `--list`).

**Non-Goals:**
- Windows installer, code signing, version metadata, icon.
- Cross-platform builds (Windows only).
- Changes to app code; no auto-update mechanism.

## Decisions

- **PyInstaller, invoked from the venv via `uv run`.** `pyinstaller` added to the root `dev` dependency group, so `uv sync` makes it available; no global install is required. Alternative: `uv run --with pyinstaller ...` — rejected, it re-resolves the tool on every build.
- **Entry point is `packages/poi-finder/src/poi_finder/app.py`.** Its `__main__` guard calls `main()`, which PyInstaller runs directly; both workspace packages are in the venv, so `poi_core` imports are collected automatically. No wrapper script needed.
- **Fixed flags in `build.ps1` at repo root:** `--onefile --name POIFinder --noconfirm --distpath dist`, plus `--paths packages/poi-finder/src --paths packages/poi-core/src --hidden-import poi_core` — PyInstaller does not follow uv editable workspace installs, so the venv alone does not collect `poi_core` (first build failed with `ModuleNotFoundError: No module named 'poi_core'`). Console mode is kept (no `--windowed`) so `--list` prints and exit codes work; the Tkinter GUI shows when run with no flags. tkinter is auto-detected by PyInstaller's hooks.
- **Smoke verification via `--list`.** `dist/POIFinder.exe --root example/SavesLocal --list` prints the fixture server, mirroring the source `main()` test, so packaging success is testable without a display.

## Risks / Trade-offs

- [One-file extraction slows startup (~2–5 s)] → accepted for a tool launched a few times per session.
- [Antivirus flags unsigned onefile exes] → documented in the build script's output; signing is out of scope.
- [`build.ps1` paths assume repo root] → script uses relative paths from the repo root and fails loudly when run elsewhere.
