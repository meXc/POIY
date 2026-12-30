# poi-block-index Specification

## Purpose

Locates the game's prefab `.blocks.nim` files and maintains an incremental AppData cache mapping vending machine block names to the prefabs that contain them, so POI block lookups are fast and save files stay read-only.

## Requirements

### Requirement: Discover prefab block files
The system SHALL locate `.blocks.nim` files under `Data/Prefabs`, derived from the selected `Localization.csv`'s game root when present, otherwise from the default Steam installation. Nested subdirectories SHALL be included. The system SHALL also read `Data/Config/blockplaceholders.xml` from the same game root when present.

#### Scenario: Default game installation used
- **WHEN** no localization-derived prefab directory exists and the default Steam game path contains `Data/Prefabs` with `.blocks.nim` files
- **THEN** those files are discovered for indexing without prompting the user

#### Scenario: Selected localization path provides game directory
- **WHEN** the user selects `<game>/Data/Config/Localization.csv` and `<game>/Data/Prefabs` exists
- **THEN** `<game>/Data/Prefabs` is used as the block scan root

#### Scenario: Placeholder config discovered from game root
- **WHEN** the selected localization path or default Steam game path yields a game root containing `Data/Config/blockplaceholders.xml`
- **THEN** that file is used to resolve vending-machine placeholder spawns

#### Scenario: Prefab directory missing
- **WHEN** neither the default game path nor the selected localization path yields a `Data/Prefabs` directory
- **THEN** the block index is empty and the application remains usable

### Requirement: Index exact target block names
The system SHALL decode `.blocks.nim` records and index a prefab for a target vending-machine block when it contains that exact block name directly, or a placeholder name that can produce that target under `blockplaceholders.xml` with `VendingEnabled` assumed `true`. Options with `sandboxoption="!VendingEnabled"` SHALL be ignored; other options SHALL be eligible. Prefix/substring matches SHALL NOT count as direct target matches.

#### Scenario: Exact block found in prefab
- **WHEN** a prefab's `.blocks.nim` contains a block record named `cntVendingMachineWater`
- **THEN** that prefab is listed under `cntVendingMachineWater` in the index

#### Scenario: Helper variant excluded
- **WHEN** a prefab's `.blocks.nim` contains only `cntVendingMachine2RandomLootHelper` and `cntVendingMachineSnacksRandomLootHelper` and no placeholder expansion is available for them
- **THEN** the prefab is not listed under `cntVendingMachine2` or `cntVendingMachineSnacksFull`

#### Scenario: Placeholder can spawn target block
- **WHEN** a prefab's `.blocks.nim` contains `cntVendingMachine2RandomLootHelper` and `blockplaceholders.xml` allows `cntVendingMachine2` for that placeholder when `VendingEnabled` is `true`
- **THEN** that prefab is listed under `cntVendingMachine2`

#### Scenario: Trader placeholder resolves to working machine
- **WHEN** a prefab's `.blocks.nim` contains `cntVendingTraderSnacksRandomLootHelper` and `blockplaceholders.xml` marks the working snack vending machine as the only `VendingEnabled` option
- **THEN** that prefab is listed under `cntVendingMachineSnacksFull`

#### Scenario: Disabled or broken option excluded
- **WHEN** a placeholder option names `cntVendingMachine2Broken` or is gated by `!VendingEnabled`
- **THEN** that option does not create a match for `cntVendingMachine2`

### Requirement: Store block cache in AppData
The system SHALL store the block-name-to-prefab cache and a metadata sidecar under the user's AppData folder (outside the saves root), writing both atomically. The sidecar SHALL record the cache version, sorted target block list, and each scanned file's size, `mtime_ns`, and matched target names.

#### Scenario: Cache write is atomic
- **WHEN** the cache is updated while a previous cache file exists
- **THEN** the new JSON replaces the old file via a same-directory temporary file and atomic rename, leaving no partial cache on failure

#### Scenario: Sidecar records fingerprints
- **WHEN** the cache is built
- **THEN** the sidecar contains the version, sorted targets, and per-file size, `mtime_ns`, and matched target names

### Requirement: Reuse unchanged file fingerprints
When the cached version and sorted target list match the current ones, the system SHALL reuse stored matches for `.blocks.nim` files whose size and `mtime_ns` are unchanged, rescan new or changed files, and drop entries for removed files. A version or target-list mismatch SHALL trigger a full rebuild.

#### Scenario: Cache reused across runs
- **WHEN** the block cache exists for the same target list and no `.blocks.nim` file changed
- **THEN** no `.blocks.nim` file is read and the cached mappings are returned

#### Scenario: Modified prefab refreshed
- **WHEN** a `.blocks.nim` file is modified after the cache was built
- **THEN** only that file is rescanned and its stale matches are replaced

#### Scenario: Removed prefab dropped
- **WHEN** a `.blocks.nim` file is deleted after the cache was built
- **THEN** its entries disappear from the cache

#### Scenario: Target list changed
- **WHEN** the stored target list no longer matches the requested targets or the cache version differs
- **THEN** the cache and sidecar are rebuilt from the scanned files

### Requirement: Resolve POI block membership
The system SHALL match prefab-category POIs by prefab name against indexed `.blocks.nim` basenames; city and spawn records SHALL NOT match. The system SHALL report a `100%` spawn chance for a direct exact block match, or `(target block prob / total prob of enabled options in its placeholder) * 100%` for placeholder matches. A missing `prob` SHALL default to `1`. When multiple paths match the same target, the highest chance SHALL be reported.

#### Scenario: Prefab with cached block matches
- **WHEN** the index lists `POIs/shop_01.blocks.nim` under `cntVendingMachine2` and a prefab POI named `shop_01` is evaluated
- **THEN** the POI is reported as containing `cntVendingMachine2` with a 100% chance

#### Scenario: Placeholder-derived chance reported
- **WHEN** a placeholder has `<block name="cntVendingMachine2" prob=".33"/>` and `<block name="cntVendingMachine2Broken" prob=".66"/>` and a prefab matches `cntVendingMachine2` only through that placeholder
- **THEN** the POI is reported as containing `cntVendingMachine2` with a 33.3% chance

#### Scenario: Missing prob defaults to one
- **WHEN** a placeholder has an enabled option without a `prob` attribute and another enabled option with `prob="1"`
- **THEN** each option contributes weight 1 to the total and to its target's chance

#### Scenario: Trader placeholder reported as certain
- **WHEN** a prefab matches `cntVendingMachineSnacksFull` only through a trader placeholder whose only `VendingEnabled` option is `cntVendingMachineSnacksFull`
- **THEN** the POI is reported as containing `cntVendingMachineSnacksFull` with a 100% chance

#### Scenario: Disabled option ignored in probability total
- **WHEN** a placeholder contains an option with `sandboxoption="!VendingEnabled"`
- **THEN** its `prob` is excluded from both matching and the probability denominator

#### Scenario: City or spawn record evaluated
- **WHEN** a block filter is applied to a city zone or spawn point
- **THEN** the record does not match regardless of its name

### Requirement: Tolerate unreadable block files and cache
The system SHALL skip truncated or malformed `.blocks.nim` files and unreadable cache files without failing the whole index, and SHALL never write to the saves root.

#### Scenario: Truncated block file
- **WHEN** one `.blocks.nim` file is truncated or malformed
- **THEN** that file is skipped, the remaining files are indexed, and no exception escapes

#### Scenario: Corrupt cache file
- **WHEN** the AppData cache JSON or sidecar is corrupt
- **THEN** the cache is treated as empty and rebuilt from the scanned files

#### Scenario: Saves root untouched
- **WHEN** the block cache is created or refreshed
- **THEN** all written files are under the user's AppData folder and no file under the saves root is created, modified, or deleted

### Requirement: Tolerate unreadable placeholder config
The system SHALL treat a missing, unreadable, or malformed `blockplaceholders.xml` as "no placeholder expansion available" without failing the whole index. In that case direct `.blocks.nim` matches SHALL still be indexed.

#### Scenario: Placeholder config missing
- **WHEN** no `blockplaceholders.xml` can be read from the resolved game root
- **THEN** direct block matches are still returned and placeholder-only matches are omitted

#### Scenario: Placeholder config malformed
- **WHEN** `blockplaceholders.xml` is malformed
- **THEN** the index build continues without raising an exception and direct block matches remain available
