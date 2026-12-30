# Tasks

## 1. Decode `.blocks.nim` files in `poi-core`

- [x] 1.1 Create `packages/poi-core/src/poi_core/blocks.py` with `TARGET_BLOCKS` (`cntVendingMachine`, `cntVendingMachineTrader`, `cntVendingMachine2`, `cntVendingMachineEnergy`, `cntVendingMachineWater`, `cntVendingMachineSnacksFull`), `DecodedBlock`, `iter_blocks_nim`, and `BLOCK_ID_MASK`/`HEADER_STRUCT`/`BLOCK_PREFIX_STRUCT` constants matching the little-endian format; verify with unit tests in `packages/poi-core/tests/test_blocks.py` that synthetic `.blocks.nim` records decode raw/masked block IDs and UTF-8 names and that truncated files raise `ValueError`.
- [x] 1.2 Add `prefab_stems_for_block` mapping cached relative `.blocks.nim` labels to prefab names (strip directory and `.blocks.nim` suffix, exact match with case-insensitive fallback); verify with a test covering nested `POIs/` and `Parts/` labels and exact block-name filtering that excludes `*Broken` and `*RandomLootHelper` variants.

## 2. Build incremental AppData block cache

- [x] 2.1 Implement `default_cache_dir`, `default_block_cache_path`, `default_prefabs_dir`, `_write_json_atomic`, and `write_block_cache_json` in `poi_core/blocks.py` using the supplied incremental sidecar algorithm (`META_VERSION = 2`, size + `mtime_ns` fingerprints, recursive `*.blocks.nim` scan, same-directory temp file + `fsync` + `os.replace`); verify with tests in `test_blocks.py` that cache and `<cache>.meta.json` are written under a monkeypatched `APPDATA` and contain exact target-to-prefab mappings.
- [x] 2.2 Implement cache reuse and invalidation behavior (unchanged files not re-read, modified files rescanned with stale matches dropped, removed files dropped, version/target mismatch triggers full rebuild, corrupt cache/sidecar treated as empty); verify with `test_blocks.py` tests that modify file mtime/size, remove files, change target lists, and corrupt JSON, and that no file is written under a temporary saves root.
- [x] 2.3 Implement prefab source resolution (selected `Localization.csv` -> `<game>/Data/Prefabs` when present, else default Steam `Data/Prefabs`, else empty) and tolerant error handling for missing/unreadable block files; verify with `test_blocks.py` tests for each source case and a truncated `.blocks.nim` among valid ones.

## 3. Extend POI filtering logic

- [x] 3.1 Add optional `allowed_prefabs: set[str] | None = None` to `filter_records` in `packages/poi-finder/src/poi_finder/filtering.py` so a non-`None` set restricts results to `prefab` records whose name matches a cached prefab stem while preserving the name and category filters; verify with tests in `packages/poi-finder/tests/test_filtering.py` covering selected block, empty set, `None`, city/spawn exclusion, and combination with localized name search.

## 4. Add the dropdown filter to the GUI

- [x] 4.1 Add `BLOCK_FILTER_ALL` and `BLOCK_OPTIONS` constants and a `ttk.Combobox(state="readonly")` beside the category checkboxes in `PoiFinderApp` (`packages/poi-finder/src/poi_finder/app.py`), wired to `refilter()`, with option labels `<localized name> (<internal name>)` from `self.localization` (internal name alone when unavailable or key missing) rebuilt in `set_localization`; verify in `packages/poi-finder/tests/test_app.py` that the dropdown has the default plus six distinct options with expected labels for a loaded `Localization.csv` and fallback labels without it.
- [x] 4.2 Lazily build/refresh the AppData block cache on first non-default block selection (and invalidate the in-memory cache in `set_localization`), resolve the selected block's prefab stems via `prefab_stems_for_block`, pass them to `filter_records`, and catch `OSError` from cache writing so the GUI stays usable with an empty result set; verify with `test_app.py` tests using synthetic `.blocks.nim` files and a monkeypatched `APPDATA` that selecting a block shows only matching prefabs, switching back to default restores results, and result checkboxes/map/CSV export follow the filtered rows.
- [x] 4.3 Update `README.md` to mention the block filter dropdown and its AppData cache, and verify the description matches the implemented behavior.

## 5. Integration verification

- [x] 5.1 Run `uv run pytest` and `uv run black --check .` from the workspace root and verify all existing and new tests pass with no formatting issues.
- [x] 5.2 Verify packaging compatibility with `pwsh -File build.ps1` (or confirm `poi_core` hidden import covers the new module) and verify `openspec validate add-poi-block-filter --strict` passes.
