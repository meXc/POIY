# Proposal

## Why

POI names in the save data are raw prefab keys (e.g. `army_camp_07`), while players know and search for the names the game shows in-game (localized names). Searching by localized names from the game's `Localization.csv` makes the POI finder usable for players who never see raw prefab keys.

## What Changes

- Add a localization lookup: map raw prefab names to the game's localized display names using `Localization.csv`, defaulting to `%ProgramFiles(x86)%\Steam\steamapps\common\7 Days To Die\Data\Config\Localization.csv`.
- At app start, when the default file is not found, prompt **"Please select 7D2D config data path"** so the user can pick the correct path.
- When no path is given (cancel pressed), show **"no path selected, search by localised named disabled"** and disable localized-name search for the session; searching by raw names keeps working.
- Extend the GUI search so a query matches the raw POI name **or** the localized name; results display the localized name when one exists.

## Capabilities

### New Capabilities
- `poi-localization`: locating, parsing, and caching the game `Localization.csv`; startup path prompt and disable-on-cancel behavior.

### Modified Capabilities
- `poi-search-ui`: the "Search POIs by name" requirement now matches raw names and localized names, and results show the localized display name when localization is available.

## Impact

- `packages/poi-core`: new `localization` module (CSV parsing, path resolution, cache).
- `packages/poi-finder`: `filtering.py` gains localized-name matching; `app.py` gains the startup prompt, display-name column, and disabled-mode handling.
- Existing tests extended; new tests for localization parsing, prompt flow, and combined search. No changes to save files (read-only constraint stays).
