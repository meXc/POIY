# Design

## Context

See `proposal.md` – Why. Observed behavior in this checkout (PyInstaller 6.22.3, Pillow 12.3.0, Python 3.13, Tcl/Tk 9.0):

- `packages/poi-finder/src/poi_finder/map_view.py` lazily imports `PIL.Image` / `PIL.ImageTk` in `set_preview()` and `set_server()`, then constructs `ImageTk.PhotoImage`.
- `PIL.ImageTk._pyimagingtkcall()` imports the compiled `PIL._imagingtk` extension when the Tk hook is not yet registered; `_imagingtk.tkinit()` imports `PIL._tkinter_finder` (which locates `tkinter._tkinter` and `TkVersion`).
- `build/POIFinder/PYZ-00.toc` from `uv run pyinstaller POIFinder.spec` contains `PIL.ImageTk` but **not** `PIL._tkinter_finder`, while `build/POIFinder/PKG-00.toc` and `EXE-00.toc` do contain `PIL/_imagingtk.cpython-313-x86_64-linux-gnu.so`. That exact mismatch produces the reported `ModuleNotFoundError: No module named 'PIL._tkinter_finder'` inside the Tkinter callback on server selection.
- There are two committed build definitions that must stay in sync: `POIFinder.spec` (`hiddenimports=['poi_core']`) and `build.ps1` (`uv run pyinstaller ... --hidden-import poi_core`). Both omit the Pillow/Tk hidden imports.

## Goals / Non-Goals

**Goals:**
- Both build definitions bundle the runtime modules required for Pillow-backed map and preview rendering.
- Frozen executables behave like the source app when a server or prefab row is selected (no Tkinter callback exception, map and preview shown).
- Guard against regression with a repeatable check on the build definitions.

**Non-Goals:**
- Changing `map_view.py`, `app.py`, `poi-core`, dependencies, or `uv.lock`.
- Adding macOS builds, a Windows installer, code signing, or CI infrastructure.
- Bundling arbitrary Pillow plugins or replacing Pillow with another image decoder.

## Decisions

### 1. Explicit hidden imports in both build definitions
Add `PIL._tkinter_finder` and `PIL.ImageTk` to `POIFinder.spec`'s `hiddenimports` (alongside `poi_core`) and add matching `--hidden-import` flags to `build.ps1`. `PIL.ImageTk` is already collected indirectly by PyInstaller's Pillow hook in this environment, but listing it explicitly makes the dependency independent of hook heuristics; `PIL._tkinter_finder` is the module that is actually missing.

Alternatives considered:
- `--collect-submodules PIL` (or `collect_submodules("PIL")` in the spec): would fix the missing module but pulls in many unused image plugins and enlarges the one-file executable for no benefit.
- A PyInstaller runtime hook that pre-imports `PIL._tkinter_finder`: adds a hook file and still requires the module to be collected; hidden imports solve the collection problem directly.
- Removing Pillow and using `tk.PhotoImage` for everything: rejected because this Tcl/Tk 9.0 build cannot decode the `.jpg` previews required by `poi-preview`.

### 2. Keep application code and graceful degradation unchanged
The lazy imports and `except (OSError, ValueError, tk.TclError)` / `except ImportError` fallbacks in `map_view.py` stay as they are. They are correct for source runs and for missing Pillow; the bug was purely in module collection during freezing. No changes to error messages or GUI layout.

### 3. Verification at build-config and frozen-runtime levels
- **Static regression test** (pytest): read `POIFinder.spec` and `build.ps1` from the repo root and assert both declare `PIL._tkinter_finder` and `PIL.ImageTk` (plus the existing `poi_core`) as hidden imports, so the two entry points cannot drift.
- **Frozen artifact check**: rebuild with `uv run pyinstaller POIFinder.spec --noconfirm`, confirm `PIL._tkinter_finder` appears in `build/POIFinder/PYZ-00.toc`, `PIL.ImageTk` in `PYZ-00.toc`, and `PIL/_imagingtk*.so` in `EXE-00.toc`, and run `dist/POIFinder --root <fixture> --list` as a launch smoke test.
- **Frozen Pillow/Tk bridge check**: because there is no click-automation tool in this environment (`DISPLAY=:0` is available, `xdotool` is not), verify the exact failing code path on Linux by freezing a small temporary probe with the same hidden-import flags that creates `tk.Tk()`, calls `ImageTk.PhotoImage` on `packages/poi-core/tests/fixtures/SavesLocal/.../World/biomes.png` and on a generated JPEG (the same `set_server`/`set_preview` operations), and asserts both succeed without `ModuleNotFoundError`. Confirm that `build.ps1`'s flags equal the spec's hidden imports by inspection/static test; the Windows `POIFinder.exe` itself can only be built and launched on Windows.

## Risks / Trade-offs

- [Windows `build.ps1` cannot be executed on this Linux host] → Mitigation: identical hidden-import flags plus the static parity test and a successful Linux frozen probe; call out the Windows-only final smoke check explicitly.
- [PyInstaller/Pillow hook behavior changes in future versions] → Mitigation: explicit hidden imports are hook-independent, and the regression test fails loudly if they are removed.
- [One-file executable size/startup time] → Unchanged: only two small pure-Python modules are added.

## Migration Plan

1. Update `POIFinder.spec` and `build.ps1` with the hidden imports.
2. Add the build-config regression test and run `uv run pytest` and `uv run black --check .`.
3. Rebuild via `POIFinder.spec`, inspect the TOCs, and run the frozen Pillow/Tk probe plus `--list` smoke check.
4. Sync the delta spec into `openspec/specs/app-packaging/spec.md` on archive; no changes to user data, caches, or CLI flags, so rollback is a code revert and rebuild.

## Open Questions

None.
