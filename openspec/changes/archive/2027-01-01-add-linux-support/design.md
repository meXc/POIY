# Design

## Context

Default path resolution is currently split across three `poi-core` modules, each hard-coding a Windows environment variable:

- `discovery.default_root()` reads `APPDATA` and returns `<APPDATA>/7DaysToDie/SavesLocal` even when absent.
- `localization.default_localization_path()` reads `ProgramFiles(x86)` and returns `<base>/Steam/steamapps/common/7 Days To Die/Data/Config/Localization.csv` even when absent (so the GUI prompts).
- `blocks.default_game_dir(localization_path)` first derives the game root from a chosen `Localization.csv` (`parent.parent.parent`, requiring `Data/`), then falls back to `ProgramFiles(x86)/Steam/steamapps/common/7 Days To Die` if `Data/` exists; `default_prefabs_dir()` and `default_blockplaceholders_path()` derive from it, and `previews.resolve_preview()` uses `default_prefabs_dir()`.

See `proposal.md` for motivation and the delta specs for the required Linux candidate order and observable behavior.

## Goals / Non-Goals

**Goals:**
- Resolve saves root, `Localization.csv`, game prefabs/placeholders, and preview images automatically on Linux from the snap Steam layout and common Steam/XDG layouts.
- Keep one ordered candidate list per concern shared by all consumers, with Windows behavior bit-for-bit unchanged.
- Preserve read-only access to game and save files and the existing `--root` / `--localization` overrides.

**Non-Goals:**
- macOS support, Steam library manifests / `libraryfolders.vdf` parsing, or arbitrary Steam library discovery.
- Changing the block cache location (`default_cache_dir()` already falls back to `~/.poi_finder` when `APPDATA` is unset) or the Windows PyInstaller packaging (`build.ps1`, `POIFinder.spec`).
- Adding an in-GUI folder picker for the saves root; `--root` and the existing runtime `set_saves_root` API stay as they are.

## Decisions

### 1. Shared candidate-path module in `poi-core`
Add `packages/poi-core/src/poi_core/paths.py` as the single source of truth:

- `is_linux() -> bool`: `sys.platform.startswith("linux")`.
- `linux_saves_roots() -> list[Path]`: resolves `~/snap/steam/common/.local/share/7DaysToDie/SavesLocal`, `$XDG_DATA_HOME/7DaysToDie/SavesLocal` (or `~/.local/share/7DaysToDie/SavesLocal`), `~/.var/app/com.valvesoftware.Steam/data/7DaysToDie/SavesLocal`, with duplicates removed while preserving order.
- `linux_game_dirs() -> list[Path]`: resolves `~/snap/steam/common/.local/share/Steam/steamapps/common/7 Days To Die`, `$XDG_DATA_HOME/Steam/steamapps/common/7 Days To Die` (or `~/.local/share/Steam/steamapps/common/7 Days To Die`), `~/.steam/steam/steamapps/common/7 Days To Die`, `~/.var/app/com.valvesoftware.Steam/.local/share/Steam/steamapps/common/7 Days To Die`, deduplicated in order.
- `default_saves_roots()` and `default_game_dirs()`: return the Linux candidate lists on Linux, otherwise the Windows-derived single candidate (when `APPDATA` / `ProgramFiles(x86)` is set) or an empty list.

Use `Path.home()` (which honors `HOME` under pytest `monkeypatch`) and ignore empty or relative `XDG_DATA_HOME` values per the XDG Base Directory spec. `first_existing_dir` / `first_existing_file` helpers encapsulate the "first existing" selection.

Alternatives considered:
- *Append Linux paths to the existing Windows env-based paths on all platforms*: rejected because a stray `APPDATA` or `ProgramFiles(x86)` (e.g. Wine prefix) on Linux would shadow the snap Steam folders, and Windows users have no reason to probe `~/snap`.
- *Put the candidate lists inline in each module*: rejected because localization, block index, and previews must agree on game-root priority, and divergence would cause the localization prompt to succeed while block/preview lookup fails.

### 2. Existing public entry points keep their names and contracts
- `discovery.default_root()`: on Linux, return the first existing directory from `default_saves_roots()`, or the first candidate (snap path) when none exist — matching the current guarantee that the UI shows a "No servers found under ..." message rather than crashing. On Windows, return `<APPDATA>/7DaysToDie/SavesLocal` as before.
- `localization.default_localization_path()`: on Linux, return the first `<game_dir>/Data/Config/Localization.csv` that `is_file()`, or `None` when none exist, preserving the startup prompt/cancel behavior. On Windows, keep the existing return value (path even when the file is absent) so existing tests and prompt semantics stay intact.
- `blocks.default_game_dir(localization_path)`: keep the localization-derived check first (`parent.parent.parent` with `Data/`), then on Linux pick the first `default_game_dirs()` entry whose `Data` directory exists; on Windows keep the `ProgramFiles(x86)` check. `default_prefabs_dir`, `default_blockplaceholders_path`, and `previews.resolve_preview()` need no signature changes.

### 3. Documentation and CLI help
Update `app.py` `--root` and `--localization` help strings to describe platform defaults briefly, and update `README.md` run/default-root notes to document the Linux candidates (snap first) and that `--root` / `--localization` still override them.

## Risks / Trade-offs

- [Snap/Flatpak confinement or permissions prevent reading the shared host folders] → The app runs on the host with the user's own home permissions; if a specific install is still unreadable, `--root` / `--localization` and the localization path prompt provide explicit overrides.
- [Game installed in a non-default Steam library folder] → Out of scope for automatic discovery; `--root` and `--localization` (or selecting the config path at prompt, which also derives the game root for blocks/previews) cover it.
- [Existing Windows tests running on a Linux CI host] → Platform tests must explicitly control the platform check (e.g. monkeypatching `poi_core.paths.sys.platform` or `is_linux`) and `HOME`/`XDG_DATA_HOME`, so Windows behavior stays verified on Linux and Linux behavior stays verified on Windows.
- [Candidate order changes actual behavior when several installs exist] → Snap Steam is first because it is the reported setup; an explicit `--localization` path takes precedence over all candidates for game-derived features.

## Migration Plan

No migration needed: no stored data format, cache schema, or CLI flag changes. Rollback is a code revert to the previous Windows-only defaults.

## Open Questions

None.
