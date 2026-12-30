# Design

## Context

See `proposal.md` for motivation. The current code has three relevant parts:

- `poi_core.index.build_index` reads only `World/prefabs.xml`, `World/zones.json`, and `World/spawnpoints.xml` into `PoiRecord` instances; prefab names in `prefabs.xml` match the stems of `<name>.blocks.nim` files in the game's `Data/Prefabs` tree.
- `poi_core.localization` parses `Localization.csv` (column 0 = lowercased key, column 6 = English display name) and already loads arbitrary keys such as `cntVendingMachine*`.
- `poi_finder.filtering.filter_records` and `poi_finder.app.PoiFinderApp` implement the name search, category checkboxes, checkboxes, map, and CSV export.

Verified against the installed game data: `.blocks.nim` files live under `Data/Prefabs/{POIs,Parts,RWGTiles,Test}` (1866 files), with a little-endian `<II` header (unknown_version, block_count) followed by `<IB` (u32 raw_block_id, u8 name_length) + UTF-8 name records. Exact matches for the six target blocks occur in 1–16 prefabs each; helper/broken variants such as `cntVendingMachine2RandomLootHelper` (169 files) and `cntVendingMachine2Broken` (38 files) are common and must not count. In `Localization.csv`, five of the six target keys resolve to the same English label `Vending Machine`; `cntVendingMachine` resolves to `Player Vending Machine` and `cntVendingMachineTrader` to `Vending Machine Rental`.

## Goals / Non-Goals

**Goals:**
- Provide fast exact-block filtering for the six requested vending machine blocks without changing `PoiRecord` or the save parsers.
- Keep the block index incremental and stored in user AppData, never in the saves root.
- Keep existing startup localization flow and CLI flags unchanged.

**Non-Goals:**
- Indexing arbitrary block names chosen by the user in the GUI (the cache builder accepts a target list so tests and future changes can extend it).
- Multi-select block filtering or matching broken/helper block variants.
- Adding a separate CLI flag or path prompt for the prefab directory.

## Decisions

### 1. Dedicated `poi_core.blocks` module using the supplied incremental algorithm
Port the user-provided `.blocks.nim` reader and cache builder into `packages/poi-core/src/poi_core/blocks.py`, exposing `TARGET_BLOCKS` (the six internal names in the requested order), `iter_blocks_nim`, `write_block_cache_json`, `load_block_cache`, and `prefab_stems_for_block`. Keep `BLOCK_ID_MASK = 0x7FF`, `HEADER_STRUCT = "<II"`, `BLOCK_PREFIX_STRUCT = "<IB"`, and `META_VERSION = 2`.

Retain the incremental sidecar design: version + sorted targets + per-file `{size, mtime_ns, matched_names}`; derive `file_to_names` from the previous cache only when targets and version match; skip rescanning unchanged files; drop stale entries for changed/removed files; break out of a file's record loop once all targets are found; write cache and sidecar via same-directory temporary file + `fsync` + `os.replace`.

Call `write_block_cache_json` with `recursive=True` and `relative_paths=True` so nested `POIs/` and `Parts/` files are included and labels look like `POIs/trader_bob.blocks.nim`. Alternative considered: store absolute paths; rejected because they would tie the cache to a single game install and complicate stem lookup.

### 2. AppData cache location and shared lifetime
Store `block_cache.json` and `block_cache.json.meta.json` in `%APPDATA%\POIFinder\` (fallback `Path.home() / ".poi_finder"` when `APPDATA` is unset). The cache belongs to the game installation rather than a server save, so it is shared across servers and never invalidated by `poi_core.index.clear_cache()`. The write path is resolved via `os.environ["APPDATA"]` at call time so tests can redirect it with `monkeypatch`.

Alternative considered: storing the cache under `%APPDATA%\7DaysToDie\`; rejected to avoid mixing app-owned files into the game's own settings directory (user chose a dedicated POIFinder AppData folder).

### 3. Prefab source resolution without new prompts
Derive the scan root as follows:
1. If a `Localization.csv` path is known and `<path>.parent.parent / "Prefabs"` is a directory, use it (handles both default Steam installs and the directory-picker flow in `resolve_localization_path`).
2. Otherwise use `%ProgramFiles(x86)%\Steam\steamapps\common\7 Days To Die\Data\Prefabs` (shared with `localization.default_localization_path`).
3. If neither exists, treat the block cache as empty.

Alternative considered: prompting for `Data/Prefabs` separately; rejected because it would add a startup prompt and conflict with the packaged startup flow specified in `app-packaging`.

### 4. Lazy cache build and stem-based POI lookup
Build/refresh the cache lazily when the user first selects a non-default block option, keeping the resulting cache dict on the app instance. This avoids scanning ~1866 files on startup while keeping repeated selection cheap thanks to the sidecar fingerprints. Invalidate the in-memory cache when `set_localization` receives a new path.

`prefab_stems_for_block(cache, block)` derives stems by stripping the relative directory and the `.blocks.nim` suffix from cached labels. `filter_records` gains an optional `allowed_prefabs: set[str] | None = None` parameter (backwards-compatible trailing argument): when not `None`, only `prefab` records whose `name` is in `allowed_prefabs` pass (exact match, with a case-insensitive fallback for server-side casing differences); city and spawn records are excluded. The GUI passes `None` for the default option and the stem set for a selected block, so an empty/missing cache yields zero matches rather than an unfiltered list.

Alternative considered: adding a `blocks` field to `PoiRecord` and populating it in `build_index`; rejected because it would require reading game files for every server index and couple save indexing to the game install.

### 5. Dropdown wiring and localized labels
Place a `ttk.Combobox(state="readonly")` in a frame packed beside the existing `cat_frame`, with values `[BLOCK_FILTER_ALL, *labeled_targets]` where `BLOCK_FILTER_ALL = "All blocks"`. Option labels are computed from `self.localization` (lowercased key lookup) as `f"{localized} ({block})"`, or just `block` when localization is unavailable or the key is missing/absent. Rebuild the option list in `set_localization` so labels update after localization loads; changing the dropdown calls `refilter()`, which already refreshes results, checks, and map.

Alternative considered: showing only the localized name; rejected because five of six CSV entries are identical (`Vending Machine`), making options indistinguishable (confirmed with the user).

## Risks / Trade-offs

- **[Risk] Ambiguous localized names** → Always append the internal block name to the localized label; fall back to the internal name when localization is off.
- **[Risk] False positives from broken/helper variants** → Index and filter exact block names only; this deliberately excludes `cntVendingMachine*Broken` and `*RandomLootHelper` records.
- **[Risk] First-use scan latency over ~1866 `.blocks.nim` files** → Lazy build on first block selection, early exit once all six targets are found in a file, and incremental sidecar reuse on subsequent runs.
- **[Risk] Game update changes `.blocks.nim` contents or binary layout** → `(size, mtime_ns)` fingerprints detect changed files and rescan them; truncated/malformed records are skipped so one bad file does not break the index.
- **[Risk] AppData cache or sidecar is corrupt, or AppData is not writable** → Corrupt JSON is treated as empty and rebuilt; an `OSError` during cache writing is caught by the GUI, which leaves the block filter empty without crashing the app.
- **[Risk] Case mismatch between `prefabs.xml` names and `.blocks.nim` stems** → Exact stem match first, case-insensitive fallback; no mismatches were found in the example fixture against the installed game data.

## Migration Plan

No data migration or changes to save files are required. On first selection of a block filter, the cache is created in `%APPDATA%\POIFinder\`. When delta specs are archived, `poi-block-index` becomes a new main spec and `poi-search-ui` gains the block-filter requirements. Rollback consists of removing the new module, dropdown, and optional filter parameter; previously generated cache files in AppData are inert and can be deleted.
