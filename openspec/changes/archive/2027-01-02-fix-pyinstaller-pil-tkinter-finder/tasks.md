# Tasks

## 1. Build definitions

- [x] 1.1 Add `PIL._tkinter_finder` and `PIL.ImageTk` to `hiddenimports` in `POIFinder.spec` alongside `poi_core`; verify `Analysis(...)` lists all three modules
- [x] 1.2 Add matching `--hidden-import PIL._tkinter_finder` and `--hidden-import PIL.ImageTk` flags to the `uv run pyinstaller` command in `build.ps1`; verify the hidden-import sets in both build definitions match

## 2. Regression coverage

- [x] 2.1 Add a pytest test that reads `POIFinder.spec` and `build.ps1` and asserts both declare `poi_core`, `PIL.ImageTk`, and `PIL._tkinter_finder` as hidden imports; verify with `uv run pytest` and `uv run black --check .`

## 3. Frozen build verification

- [x] 3.1 Rebuild with `uv run pyinstaller POIFinder.spec --noconfirm` and verify `PIL._tkinter_finder` and `PIL.ImageTk` appear in `build/POIFinder/PYZ-00.toc`, `PIL/_imagingtk*.so` appears in `build/POIFinder/EXE-00.toc`, and `dist/POIFinder --root packages/poi-core/tests/fixtures/SavesLocal --list` prints the fixture server and exits successfully
- [x] 3.2 Verify the exact failing code path in a frozen executable on Linux: freeze a temporary one-file probe with the same hidden imports that creates `tk.Tk()` and calls `ImageTk.PhotoImage` on the fixture `biomes.png` and a generated `.jpg` (matching `MapPanel.set_server` / `set_preview`), run it under `DISPLAY=:0`, assert both images load with no `ModuleNotFoundError`, and remove the temporary probe files

## Workflow follow-up

- On a Windows host, build with `pwsh -File build.ps1` and launch `dist/POIFinder.exe --root <fixture>` to confirm server map and prefab preview rendering in the Windows executable (cannot be executed on this Linux host; hidden-import parity is covered by tasks 1.2 and 2.1).
- Archive the change (with spec sync) after implementation passes review.
