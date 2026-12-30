# Proposal

## Why

The vending-machine block filter currently matches only prefabs whose `.blocks.nim` directly names one of the six target vending blocks, which misses prefabs that place vending machines through random placeholder helpers (for example `cntVendingMachine2RandomLootHelper`, `cntVendingMachineSnacksRandomLootHelper`, trader-specific helpers, and `cntAllVendingMachinesRandomLootHelper`). Users also cannot see how likely a selected vending machine is to appear when a prefab uses a random placeholder.

## What Changes

- Extend block-index discovery so prefab membership for a selected vending machine includes possible spawns declared in the game's `Data/Config/blockplaceholders.xml`, assuming `VendingEnabled` is `true`.
- Treat placeholder resolution as VendingEnabled-aware: options gated by `!VendingEnabled` are ignored, options gated by `VendingEnabled` are eligible, and ungated options remain eligible; a prefab matches a selected machine when a direct block or an enabled placeholder path can produce that machine.
- Compute a spawn chance for the selected vending machine: `100%` for a direct block match; when matched through a placeholder, `(target prob / total prob of all enabled options in that placeholder) * 100%`. Options with `sandboxoption="!VendingEnabled"` are ignored (both matching and totals); options with `sandboxoption="VendingEnabled"` or no sandbox option are included; missing `prob` defaults to `1`.
- For trader-specific vending placeholders, the working vending machine resolves to `100%` when `VendingEnabled` is `true` (matching observed game config where the working machine is the only enabled option).
- Add a GUI-only "Chance" column to POI results that shows the selected vending machine's spawn chance when a vending-machine filter is active, and is blank when no vending-machine filter is selected.
- Add a "100% only" checkbox next to the Block dropdown that, when checked and a vending-machine filter is active, restricts results to prefab POIs with a 100% spawn chance for the selected machine (direct matches and trader-enabled working machines); it has no effect when no vending-machine filter is selected.
- Keep CSV export columns unchanged (`name,category,x,y,z`).
- Keep the existing exact block-name dropdown options and exact-name/direct-match behavior; broken/random-helper block names themselves are still not selectable targets.

## Capabilities

### New Capabilities
<!-- None. -->

### Modified Capabilities
- `poi-block-index`: Resolve vending-machine block membership through `blockplaceholders.xml` (VendingEnabled=true) and expose per-prefab spawn chance for the selected target.
- `poi-search-ui`: Show a GUI-only spawn-chance column for the active vending-machine filter and keep it blank when no block filter is selected.

## Impact

- Affected code: `packages/poi-core/src/poi_core/blocks.py` (placeholder parsing, cache/index shape, chance lookup), `packages/poi-finder/src/poi_finder/app.py` (results column/display), `packages/poi-finder/src/poi_finder/filtering.py` or result-row composition as needed, and related tests under `packages/poi-core/tests/` and `packages/poi-finder/tests/`.
- Affected data/config: reads game `Data/Config/blockplaceholders.xml` from the same derived game root/default Steam install used for prefab discovery; cache format/version will need to account for placeholder-derived chances.
- No new dependencies. Save files remain read-only; cache remains under user AppData.
