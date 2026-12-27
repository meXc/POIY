# Proposal

## Why

Players of 7 Days to Die cannot easily look up where points of interest (POIs) are on a server's world: the data lives in scattered save files (`prefabs.xml`, `zones.json`, `spawnpoints.xml`) per server subfolder under the game's saves directory, with no built-in browsing tool. A GUI POI finder lets a player search POI names, see coordinates, and jump between servers they host locally.

## What Changes

- New Python desktop GUI application ("POI Finder") that:
  - Scans a configurable saves root (default `%APPDATA%\7DaysToDie\Saves`, example fixture at `example/SavesLocal`) and lists each server subfolder, labeled by its `hosts.txt` server address and `RemoteWorldInfo.xml` world/game name.
  - Parses each server's `World/prefabs.xml` (prefab POIs), `World/zones.json` (named city zones), and `World/spawnpoints.xml` (spawn points) into searchable POI records.
  - Provides interactive search (case-insensitive substring), filtering by POI category and by server, with results showing name, category, and `x,y,z` position.
  - Lets users copy a coordinate to the clipboard and export filtered results as CSV.
- New uv workspace with a library package (parsing/indexing) and a GUI app package, plus dev tooling: `pytest` for tests and `black` for formatting.

## Capabilities

### New Capabilities

- `save-discovery`: Discovering server save folders under a saves root and labeling them with server address (`hosts.txt`) and world/game name (`RemoteWorldInfo.xml`).
- `poi-indexing`: Parsing `prefabs.xml`, `zones.json`, and `spawnpoints.xml` into POI records, caching per-server indexes, and tolerating missing or malformed files.
- `poi-search-ui`: The GUI behavior — server/world selection, search and category filtering, result display, coordinate copy, and CSV export.

### Modified Capabilities

_(none — greenfield project, no existing specs)_

## Impact

- New code: uv workspace at project root with two packages (e.g. `poi-core` library, `poi-finder` GUI app).
- Dependencies: Python standard library only for parsing (`xml.etree`, `json`) and GUI (`tklib/tkinter`); dev dependencies `pytest` and `black`.
- Uses read-only access to `%APPDATA%\7DaysToDie\Saves` save data; nothing is written into game saves.
- Example fixture `example/SavesLocal/91E3E5D969F86844BDFB8BFC950A350E` serves as test data.
