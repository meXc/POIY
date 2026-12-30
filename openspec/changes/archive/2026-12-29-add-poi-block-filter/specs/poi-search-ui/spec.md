# Spec Delta

## ADDED Requirements

### Requirement: Block filter dropdown
The GUI SHALL provide a single-select dropdown next to the `prefab`, `city`, `spawn` category checkboxes with an unfiltered default option plus one option for each of the six internal block names: `cntVendingMachine`, `cntVendingMachineTrader`, `cntVendingMachine2`, `cntVendingMachineEnergy`, `cntVendingMachineWater`, and `cntVendingMachineSnacksFull`.

#### Scenario: Default option
- **WHEN** the application starts
- **THEN** the dropdown is set to the unfiltered default option and no block restriction is applied

#### Scenario: Six block options available
- **WHEN** the user opens the dropdown
- **THEN** it lists the unfiltered default option followed by one option per requested block name

### Requirement: Localized block option labels
Each block option SHALL be labeled `<localized name> (<internal name>)`, where the localized name is looked up from the loaded `Localization.csv` by the exact internal block name, falling back to the internal name alone when localization is unavailable or the key is absent.

#### Scenario: Localized labels shown
- **WHEN** `Localization.csv` maps `cntVendingMachine` to `Player Vending Machine` and `cntVendingMachine2` to `Vending Machine`
- **THEN** the dropdown shows `Player Vending Machine (cntVendingMachine)` and `Vending Machine (cntVendingMachine2)` as distinct options

#### Scenario: Localization unavailable
- **WHEN** localization is disabled or a block key is missing from `Localization.csv`
- **THEN** that option is labeled with its internal name (for example `cntVendingMachineTrader`) and the dropdown remains usable

### Requirement: Combine block filter with name and category filters
When a block option is selected, the GUI SHALL show only prefab POIs whose `.blocks.nim` contains that exact block, further restricted by the active category checkboxes and the case-insensitive raw/localized name search. Selecting the unfiltered default option SHALL remove the block restriction. Result display, coordinate copy, checkboxes, map rendering, and CSV export SHALL operate on the resulting filtered rows.

#### Scenario: Block selected with empty search
- **WHEN** the user selects `cntVendingMachineWater` and leaves the name search empty with all categories checked
- **THEN** only prefab POIs containing the exact `cntVendingMachineWater` block are listed

#### Scenario: Block combined with name search and category
- **WHEN** the user selects `cntVendingMachine2`, searches `shop`, and unchecks `city` and `spawn`
- **THEN** only prefab POIs matching `shop` (raw or localized) and containing `cntVendingMachine2` are listed

#### Scenario: Return to unfiltered
- **WHEN** the user switches the dropdown back to the default option
- **THEN** all POIs matching the name and category filters are listed again

#### Scenario: Block cache unavailable
- **WHEN** no prefab `.blocks.nim` files or block cache are available and the user selects a block option
- **THEN** no matching POIs are listed, no error is raised, and the rest of the GUI stays usable
