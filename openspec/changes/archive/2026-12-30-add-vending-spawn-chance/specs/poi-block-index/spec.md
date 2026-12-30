# Spec Delta

## MODIFIED Requirements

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

## ADDED Requirements

### Requirement: Tolerate unreadable placeholder config
The system SHALL treat a missing, unreadable, or malformed `blockplaceholders.xml` as "no placeholder expansion available" without failing the whole index. In that case direct `.blocks.nim` matches SHALL still be indexed.

#### Scenario: Placeholder config missing
- **WHEN** no `blockplaceholders.xml` can be read from the resolved game root
- **THEN** direct block matches are still returned and placeholder-only matches are omitted

#### Scenario: Placeholder config malformed
- **WHEN** `blockplaceholders.xml` is malformed
- **THEN** the index build continues without raising an exception and direct block matches remain available
