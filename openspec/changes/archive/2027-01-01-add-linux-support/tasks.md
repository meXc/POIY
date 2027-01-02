# Tasks

## 1. Shared candidate-path resolution in poi-core

- [x] 1.1 Add `packages/poi-core/src/poi_core/paths.py` with platform detection (`is_linux`), ordered Linux saves and game-install candidate builders using `Path.home()` and `XDG_DATA_HOME` (empty/relative ignored, duplicates removed in order), Windows fallback builders, and `first_existing_dir` / `first_existing_file` helpers; verify with new `packages/poi-core/tests/test_paths.py` covering candidate order, `XDG_DATA_HOME` set vs unset, and Windows vs Linux branches via `uv run pytest packages/poi-core/tests/test_paths.py`.

## 2. Linux saves root discovery

- [x] 2.1 Update `default_root()` in `packages/poi-core/src/poi_core/discovery.py` to select the first existing directory from the shared saves candidates on Linux and fall back to the primary snap candidate when none exist, while keeping Windows behavior unchanged; add tests in `packages/poi-core/tests/test_discovery.py` for snap, XDG, `XDG_DATA_HOME` unset, Flatpak, no-candidate fallback, and `--root` override, and verify `uv run pytest packages/poi-core/tests/test_discovery.py`.

## 3. Linux game data, localization, and preview resolution

- [x] 3.1 Update `default_game_dir()` in `packages/poi-core/src/poi_core/blocks.py` to use the shared game-root candidates on Linux (`Data` directory presence), keeping localization-derived roots first and Windows behavior unchanged; add tests in `packages/poi-core/tests/test_blocks.py` for snap, XDG, `~/.steam/steam`, Flatpak, no-game-install, and `Data/Prefabs` / `blockplaceholders.xml` resolution, and verify `uv run pytest packages/poi-core/tests/test_blocks.py`.
- [x] 3.2 Update `default_localization_path()` in `packages/poi-core/src/poi_core/localization.py` to return the first existing `<game_dir>/Data/Config/Localization.csv` from the shared game-root candidates on Linux (or `None` when absent), keeping Windows behavior unchanged; add tests in `packages/poi-core/tests/test_localization.py` and `packages/poi-finder/tests/test_app.py` for first-match priority and the prompt/cancel flow when no Linux candidate has the file, and verify `uv run pytest packages/poi-core/tests/test_localization.py packages/poi-finder/tests/test_app.py`.
- [x] 3.3 Add Linux default-game-root cases to `packages/poi-core/tests/test_previews.py` verifying `resolve_preview()` finds `Data/Prefabs/POIs/<prefab>.jpg` under the Linux candidate (including case-insensitive match) when no localization path is given, and verify `uv run pytest packages/poi-core/tests/test_previews.py`.

## 4. CLI help and documentation

- [x] 4.1 Update `--root` and `--localization` help text in `packages/poi-finder/src/poi_finder/app.py` and the default-path / run notes in `README.md` to document the Linux candidates (snap Steam first) and that explicit overrides still win; verify `uv run poi-finder --help` output and check README commands match actual CLI flags.

## 5. Full verification

- [x] 5.1 Run `uv run pytest`, `uv run black --check .`, and a `--list` smoke check against a temporary snap-style saves folder (`uv run poi-finder --root <temp>/snap/steam/common/.local/share/7DaysToDie/SavesLocal --list`), verifying all tests pass, formatting is clean, and discovered servers are printed without modifying save files.
