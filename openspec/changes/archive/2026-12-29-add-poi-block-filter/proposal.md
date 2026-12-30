# Proposal

## Why

Players need to find POIs that contain specific placeable or trader vending machine blocks (for selling goods or buying supplies), which cannot be determined from POI names alone. The information lives in the game's per-prefab `.blocks.nim` files, which are numerous and slow to scan on every search, so the lookup must be backed by an incremental cache in the user's AppData.

## What Changes

- Add an incremental block-index cache in the user's AppData that maps target block names to the prefab `.blocks.nim` files containing them, using file size and `mtime_ns` fingerprints to avoid rescanning unchanged files.
- Index the six exact internal vending machine block names: `cntVendingMachine`, `cntVendingMachineTrader`, `cntVendingMachine2`, `cntVendingMachineEnergy`, `cntVendingMachineWater`, `cntVendingMachineSnacksFull`. Exact-name matching avoids false positives from helper/broken variants such as `cntVendingMachine2RandomLootHelper`.
- Derive the prefab scan folder (`Data/Prefabs`) from the default Steam installation or from the folder containing the selected `Localization.csv` (`Data/Config`).
- Add a single-select dropdown filter next to the `prefab`, `city`, `spawn` category checkboxes with an `Any` default plus the six vending machine options, labeled as `<localized name> (<internal name>)` using `Localization.csv` (falling back to the internal name when localization is unavailable).
- When a block option is selected, restrict results to prefab POIs whose `.blocks.nim` contains that exact block, combined with the existing name search and category checkboxes; all other filters, copy, map, and CSV export keep operating on the filtered rows.
- Keep save access read-only: the cache is written only under AppData, never under the saves root.

## Capabilities

### New Capabilities
- `poi-block-index`: Discover the game's `.blocks.nim` prefab files, decode their block records, maintain an incremental AppData cache of target-block-to-prefab mappings, and resolve POI records against that cache.

### Modified Capabilities
- `poi-search-ui`: Add a block-filter dropdown beside the category filters, with localized + internal-name option labels and combined filtering of POI results.

## Impact

- New module(s) in `packages/poi-core` for `.blocks.nim` decoding and AppData cache management; new block-filter logic and dropdown in `packages/poi-finder/src/poi_finder/app.py` and `filtering.py`.
- Existing `PoiRecord` and `ServerIndex` models stay unchanged; block membership is resolved by prefab name against the cache rather than baked into the parsed index.
- No new runtime dependencies (standard library `struct`, `json`, `tempfile` only).
- No changes to the saves root or existing CLI flags; packaged executable behavior remains compatible.
