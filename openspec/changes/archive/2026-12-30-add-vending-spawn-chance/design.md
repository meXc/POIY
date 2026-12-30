# Design

## Context

See `proposal.md` - Why. The current block index (`packages/poi-core/src/poi_core/blocks.py`) scans prefab `.blocks.nim` files and caches exact target-name hits as `block_name -> [relative .blocks.nim paths]` in `%APPDATA%\POIFinder\block_cache.json` with a sidecar meta (`version`, sorted targets, per-file fingerprints/matched names). The GUI (`packages/poi-finder/src/poi_finder/app.py`) lazily builds/loads that cache on block selection, computes allowed prefab stems, and filters prefab rows via `filter_records(..., allowed_prefabs=...)`. Results are rendered in a fixed Treeview (`sel,name,category,x,y,z,coords`); CSV export is fixed to `name,category,x,y,z` (`packages/poi-finder/src/poi_finder/export.py`).

Observed game data (Steam default install): `Data/Config/blockplaceholders.xml` defines vending placeholders including `cntVendingMachine2RandomLootHelper` (enabled total prob 0.99; working targets resolve to 0.13/0.99 = 13.13% each when `VendingEnabled` is true), `cntAllVendingMachinesRandomLootHelper` (`cntVendingMachineSnacksFull` = 0.4/1.0 = 40%), and trader-specific helpers where the working machine is the only `VendingEnabled` option (100%). Prefabs reference these helper names directly in `.blocks.nim` (e.g. 169 `cntVendingMachine2RandomLootHelper`, 104 `cntVendingMachineSnacksRandomLootHelper`, 15 `cntAllVendingMachinesRandomLootHelper`, 6 `cntVendingMachineTrader`, trader helper refs in trader/remnant POIs).

## Goals / Non-Goals

**Goals:**
- Match a selected vending target when a prefab contains it directly or via an enabled placeholder path from `blockplaceholders.xml` (assume `VendingEnabled=true`).
- Report per-prefab spawn chance for the selected target: 100% for direct match; effective enabled probability for placeholder match; highest chance when multiple paths match.
- Show chance in a GUI-only results column, blank when no block filter is active; keep CSV export unchanged.
- Keep cache incremental/atomic under AppData and tolerant of missing/malformed placeholder config.

**Non-Goals:**
- Evaluating arbitrary game conditions beyond the fixed `VendingEnabled=true` assumption.
- Modeling non-vending placeholders or unrelated block filters.
- Adding chance to CSV export or changing save-file formats.
- Supporting nested placeholder chains unless present in observed data (design allows a small bounded resolution pass, but only as needed by tests/observed config).

## Decisions

### 1. Parse `blockplaceholders.xml` into VendingEnabled-aware target probabilities
- Read `Data/Config/blockplaceholders.xml` from the same resolved game root used for prefabs (`<localization dir>/../../Config/blockplaceholders.xml` when derived, else default Steam game root).
- For each `<placeholder name="...">`, collect `<block name prob sandboxoption>` entries. Default `prob` to `1.0` when omitted. Parse defensively (skip malformed/non-contributing entries rather than failing the whole index).
- Eligibility with `VendingEnabled=true`: ignore options with `sandboxoption="!VendingEnabled"`. For all other options (including `sandboxoption="VendingEnabled"` and options with no sandbox option), include them in matching and in probability totals.
- Compute effective chance for a target block in a placeholder as `sum(prob of enabled entries that produce the target)) / sum(prob of all enabled entries in that placeholder) * 100%`. If the target appears in multiple enabled entries, sum its enabled probs before dividing. (Example: target prob `.33` over total `.99` => `33.3%`.)
- Resolution scope: resolve placeholder names encountered in `.blocks.nim` to target blocks by direct lookup in the placeholder map. Also support one level of indirection (a placeholder entry whose name is another placeholder) only if needed; cap resolution depth to avoid cycles. (The vending helpers observed are direct.)

*Alternative considered*: hardcode known vending placeholder probabilities. Rejected because it drifts from game data and misses mod/version differences; the XML is small and local.

### 2. Extend block cache to carry chance per prefab
- Bump sidecar `version` (v3) so old v2 caches rebuild cleanly.
- Cache payload becomes `block_name -> { "<relative .blocks.nim path>": <chance_percent_number> }` (percent units, e.g. `13.1313...` stored as JSON number; UI formats). Sidecar keeps per-file fingerprints and matched target metadata, but matched metadata must include the chance-bearing result (or enough info to rebuild) so unchanged-file reuse remains valid.
- `prefab_stems_for_block`/lookup helpers gain a chance-aware form (e.g. return `stem -> chance`) while preserving a simple membership path for filtering. Filtering uses membership; UI reads chance for the selected block.
- Fingerprint invalidation includes placeholder config fingerprint (size/mtime_ns, and optionally path) in sidecar metadata; when it changes or is missing/malformed-state changes in a way that affects results, rebuild/rescan as needed. Missing placeholder config is represented as "no expansion" and does not fail the build.

*Alternative considered*: keep v2 cache and compute placeholder chance only at query time by re-reading XML. Rejected because it splits source-of-truth and makes cache semantics unclear; including placeholder fingerprint keeps incremental behavior deterministic.

### 3. GUI result rows carry display chance without changing export
- Add a `chance` column to the Treeview (`sel,name,category,x,y,z,coords` becomes `sel,name,category,chance,x,y,z,coords` or equivalent visible placement near category/name). Value is formatted percent (e.g. `100%`, `13.13%`, trim insignificant trailing zeros) when a block filter is active and the row is a prefab match; blank otherwise.
- `filter_records` remains responsible for membership filtering; app computes/looks up chance for visible rows using the selected block's chance map.
- `export.py` and `write_csv` remain unchanged (`name,category,x,y,z`).

*Alternative considered*: add chance to `PoiRecord`/CSV. Rejected by clarified requirement (GUI-only) and would change export format.

### 4. "100% only" checkbox
- Add `only_100_var` (`tk.BooleanVar(value=False)`) and a `ttk.Checkbutton(text="100% only")` next to the Block dropdown in `cat_frame`, invoking `refilter` on toggle.
- In `refilter`/`active_allowed_prefabs`, compute the selected block's `chances = selected_block_chances()` once. When `only_100_var` is checked, pass only stems with `chance >= 100 - 1e-9` as `allowed_prefabs`; otherwise pass all stems in `chances`. This reuses `filter_records` unchanged and naturally combines with name/category filters; `self.filtered` drives the results table, map, checkboxes, and CSV export.
- The checkbox stays enabled and unchecked by default; when no block filter is active (`selected_block_chances() is None`), `active_allowed_prefabs()` returns `None` so the checkbox has no effect.

### 5. Tolerance and safety
- Malformed/missing `blockplaceholders.xml` => log no UI error during normal scan; treat as empty placeholder map (direct matches still work).
- Malformed `.blocks.nim` behavior remains unchanged (skip file).
- All writes remain under AppData cache dir; no writes to saves root or game dir.

## Risks / Trade-offs

- [Cache shape/version bump] -> Old cache is ignored/rebuilt automatically via version mismatch; cost is one rebuild.
- [Percent formatting/rounding] -> Store numeric percent in cache, format for display with stable trimming (e.g. up to 2-4 decimals, remove trailing zeros) so 13.1313% is readable but not misleading; tests should assert normalized display.
- [Placeholder config drift/path mismatch] -> Use same game-root derivation as prefabs; if unavailable, degrade to direct-only matches.
- [Nested/complex placeholder graphs] -> Keep resolver bounded and defensive; current vending data is flat.

## Open Questions

- None. (User clarified: chance column blank when no filter; GUI table only.)
