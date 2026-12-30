# Tasks

## 1. Block index placeholder resolution

- [x] 1.1 Add `blockplaceholders.xml` discovery next to prefab/game-root resolution (derived localization game root, then default Steam path) and parse VendingEnabled-aware placeholder options.
- [x] 1.2 Resolve selected vending target membership through direct `.blocks.nim` names and enabled placeholder references (including trader vending placeholders), excluding `!VendingEnabled` and broken/empty variants.
- [x] 1.3 Compute and persist per-prefab spawn chance for each target (100% direct; effective enabled probability for placeholder; highest chance wins) in the AppData cache, bumping cache/sidecar version and invalidation for placeholder-config changes.
- [x] 1.4 Handle missing/malformed `blockplaceholders.xml` by falling back to direct-only matches without failing the index.

## 2. GUI chance column

- [x] 2.1 Add a GUI results-table Chance column that shows the selected vending machine spawn percentage for matching prefab rows when a block filter is active.
- [x] 2.2 Keep the Chance column blank when no block filter is active and for non-prefab rows; do not add chance to CSV export.

## 3. Tests and verification

- [x] 3.1 Add/update `poi-core` tests for placeholder parsing/resolution, VendingEnabled handling, trader 100% cases, chance calculation, cache version/fingerprint behavior, and malformed/missing placeholder config.
- [x] 3.2 Add/update `poi-finder` tests for Chance column display (active filter vs no filter), placeholder-derived matches, and CSV export columns remaining `name,category,x,y,z`.
- [x] 3.3 Run `uv run pytest` and confirm all tests pass.

## 4. "100% only" checkbox

- [x] 4.1 Add unchecked-by-default "100% only" checkbox next to the Block dropdown and restrict filtered prefab rows to 100% chance matches when checked with a vending-machine filter active (no effect when unfiltered).
- [x] 4.2 Add GUI tests covering default state, 100% vs placeholder chance filtering, trader 100% placeholder, no-filter behavior, and CSV export of visible rows.
- [x] 4.3 Run `uv run pytest` and `uv run black --check .` to confirm all checks pass.
