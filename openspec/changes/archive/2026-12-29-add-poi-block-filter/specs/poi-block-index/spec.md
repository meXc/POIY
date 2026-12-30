# Spec Delta

## Purpose

Locates the game's prefab `.blocks.nim` files and maintains an incremental AppData cache mapping vending machine block names to the prefabs that contain them, so POI block lookups are fast and save files stay read-only.

## ADDED Requirements

### Requirement: Discover prefab block files
The system SHALL locate `.blocks.nim` files under the game's `Data/Prefabs` directory, derived from the directory containing the selected `Localization.csv` (its parent `Data` folder's `Prefabs` subdirectory) when that directory exists, otherwise from the default Steam installation. Nested subdirectories such as `POIs` and `Parts` SHALL be included.

#### Scenario: Default game installation used
- **WHEN** no localization-derived prefab directory exists and the default Steam game path contains `Data/Prefabs` with `.blocks.nim` files
- **THEN** those files are discovered for indexing without prompting the user

#### Scenario: Selected localization path provides game directory
- **WHEN** the user selects `<game>/Data/Config/Localization.csv` and `<game>/Data/Prefabs` exists
- **THEN** `<game>/Data/Prefabs` is used as the block scan root

#### Scenario: Prefab directory missing
- **WHEN** neither the default game path nor the selected localization path yields a `Data/Prefabs` directory
- **THEN** the block index is empty and the application remains usable

### Requirement: Index exact target block names
The system SHALL decode `.blocks.nim` records and index only exact matches for the six target block names: `cntVendingMachine`, `cntVendingMachineTrader`, `cntVendingMachine2`, `cntVendingMachineEnergy`, `cntVendingMachineWater`, and `cntVendingMachineSnacksFull`. Prefix or substring matches such as `cntVendingMachine2Broken` or `cntVendingMachine2RandomLootHelper` SHALL NOT count as matches.

#### Scenario: Exact block found in prefab
- **WHEN** a prefab's `.blocks.nim` contains a block record named `cntVendingMachineWater`
- **THEN** that prefab is listed under `cntVendingMachineWater` in the cache

#### Scenario: Helper variant excluded
- **WHEN** a prefab's `.blocks.nim` contains only `cntVendingMachine2RandomLootHelper` and `cntVendingMachineSnacksRandomLootHelper`
- **THEN** the prefab is not listed under `cntVendingMachine2` or `cntVendingMachineSnacksFull`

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
The system SHALL determine whether a POI record contains a target block by matching the POI's prefab name against the basename (before `.blocks.nim`) of paths cached for that block. Only prefab-category POIs SHALL match; city and spawn records SHALL never match a block filter.

#### Scenario: Prefab with cached block matches
- **WHEN** the cache lists `POIs/shop_01.blocks.nim` under `cntVendingMachine2` and a prefab POI named `shop_01` is evaluated
- **THEN** the POI is reported as containing `cntVendingMachine2`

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
