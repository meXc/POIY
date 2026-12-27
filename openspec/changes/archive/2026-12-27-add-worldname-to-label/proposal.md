# Proposal

## Why

Server labels today show only the game name (`gameName`), which for the example save is a date (`2026_06_29`) and is not how users recognize their world. The human-readable world name (`worldName`, e.g. `spielundspass`) lives in `RemoteWorldInfo.xml` and is shown only as a fallback, so users see a date in front of the server address instead of the world name.

## What Changes

- The server label format becomes `worldName (gameName) @ address`, e.g. `spielundspass (2026_06_29) @ 157.90.181.56:26928`.
- `worldName` is read from `RemoteWorldInfo.xml` in addition to `gameName`; both attributes feed one label.
- Fallbacks: when `worldName` is missing, the label shows `gameName @ address`; when `gameName` is missing, it shows `worldName @ address`; when both are missing (file absent, unreadable, or malformed), the folder name is used, as today. Missing `hosts.txt` keeps the existing "unknown address" behavior.
- No changes to discovery, parsing of POI files, caching, or the GUI layout beyond the label string.

## Capabilities

### New Capabilities

- None.

### Modified Capabilities

- `save-discovery`: the labeling requirement changes — the label must lead with `worldName` from `RemoteWorldInfo.xml`, show `gameName` in parentheses, and keep the existing fallbacks.

## Impact

- `packages/poi-core/src/poi_core/discovery.py`: `read_world_label()` / `ServerInfo` label composition.
- `packages/poi-core/tests/test_discovery.py`: label assertions updated; new cases for world-only and game-only labels.
- The GUI (`packages/poi-finder`) consumes `ServerInfo.display_label` unchanged; no GUI code changes expected.
- No file-format, API, or dependency changes.
