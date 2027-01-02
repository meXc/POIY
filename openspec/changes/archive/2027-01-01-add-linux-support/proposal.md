# Proposal

## Why

POI Finder currently hard-codes Windows locations (`%APPDATA%\7DaysToDie\SavesLocal` and `%ProgramFiles(x86)%\Steam\steamapps\common\7 Days To Die`), so on Linux it finds no servers and prompts for the game's config path on every launch. Linux players typically run Steam via snap, where saves and game files live under `~/snap/steam/common/.local/share/`, with additional standard Steam/XDG layouts in use.

## What Changes

- Add ordered Linux candidate folders for the default saves root, starting with `~/snap/steam/common/.local/share/7DaysToDie/SavesLocal`, then XDG/`~/.local/share` Steam data locations; pick the first existing folder and fall back to the primary candidate when none exist.
- Add ordered Linux candidate folders for the default game install root, starting with `~/snap/steam/common/.local/share/Steam/steamapps/common/7 Days To Die` (whose `Data/` subfolder holds `Config/Localization.csv`, `Prefabs`, and `Config/blockplaceholders.xml`), plus standard Steam/Flatpak locations; pick the first existing game root.
- Share the Linux game-root candidate list between localization, block-index, and preview resolution, so selecting/cancelling the localization prompt does not break block filtering or previews on Linux.
- Keep Windows default path behavior unchanged; Linux candidates only apply on Linux. `--root` and `--localization` overrides continue to take precedence, and all game/save file access remains read-only.
- Update CLI help text, README, and unit tests to cover Linux candidate discovery and selection order.

## Capabilities

### New Capabilities
- none

### Modified Capabilities
- `save-discovery`: default saves root tries multiple Linux folders in priority order and selects the first existing one.
- `poi-localization`: default `Localization.csv` location tries multiple Linux game install folders in priority order.
- `poi-block-index`: default game root resolution (`Data/Prefabs`, `Data/Config/blockplaceholders.xml`) tries multiple Linux game install folders in priority order.
- `poi-preview`: preview image lookup uses the same Linux default game-root candidates.

## Impact

- `packages/poi-core/src/poi_core/discovery.py` (`default_root`), `localization.py` (`default_localization_path`), `blocks.py` (`default_game_dir`, `default_prefabs_dir`, `default_blockplaceholders_path`), `previews.py` (via `default_prefabs_dir`), plus a shared path-resolution helper in `poi-core`.
- `packages/poi-finder/src/poi_finder/app.py` (CLI help text) and `README.md`.
- Tests in `packages/poi-core/tests/` and `packages/poi-finder/tests/`; cache dir behavior (`~/.poi_finder` when `APPDATA` is unset) and the Windows PyInstaller build (`build.ps1`, `POIFinder.spec`) are unchanged.
