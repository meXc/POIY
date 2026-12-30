# Spec Delta

## ADDED Requirements

### Requirement: Show vending spawn chance column
The GUI SHALL show a "Chance" column in the results table. When a vending-machine block filter is active, the column SHALL show the selected vending machine's spawn chance for each matching prefab row as a percentage. When no vending-machine block filter is active, the column SHALL be blank for all rows. City and spawn rows SHALL show a blank chance value.

#### Scenario: No block filter selected
- **WHEN** the block filter is set to the unfiltered default option
- **THEN** the results table shows the Chance column with blank values

#### Scenario: Direct block match filtered
- **WHEN** a vending-machine block filter is active and a matching prefab contains that exact block directly
- **THEN** the row's Chance column shows `100%`

#### Scenario: Placeholder match filtered
- **WHEN** a vending-machine block filter is active and a matching prefab can spawn that block only through a placeholder with a 13% effective enabled probability
- **THEN** the row's Chance column shows `13%`

#### Scenario: Trader placeholder filtered
- **WHEN** a vending-machine block filter is active and the match comes from a trader placeholder whose working vending machine is the only `VendingEnabled` option
- **THEN** the row's Chance column shows `100%`

### Requirement: Filter to 100% vending chance only
The GUI SHALL provide an unchecked-by-default "100% only" checkbox next to the Block dropdown. When checked with a vending-machine block filter active, only prefab POIs with a 100% chance for the selected machine SHALL be shown; chance-below-100% placeholder matches SHALL be excluded. When no block filter is active, the checkbox SHALL have no effect. Result display, copy, map, and CSV export SHALL operate on the resulting rows.

#### Scenario: Checkbox unchecked by default
- **WHEN** the application starts
- **THEN** the "100% only" checkbox is unchecked and all matching POIs for the selected block are shown

#### Scenario: Checked while vending filter active
- **WHEN** `cntVendingMachine2` is selected, one prefab contains that block directly, and another only reaches it via a placeholder with a 33.3% chance
- **THEN** with "100% only" checked only the direct-match prefab is listed

#### Scenario: Trader 100% placeholder kept
- **WHEN** `cntVendingMachineSnacksFull` is selected and a trader prefab reaches it through a placeholder whose only `VendingEnabled` option is the working machine (100%)
- **THEN** with "100% only" checked that trader prefab is listed

#### Scenario: Checked with no vending filter
- **WHEN** the dropdown is set to the unfiltered default option and "100% only" is checked
- **THEN** results are unchanged and still determined by the name search and category checkboxes

#### Scenario: Combined with name search and export
- **WHEN** "100% only" is checked with a vending filter active, a name search is typed, and results are exported
- **THEN** only visible rows matching all active filters are listed and exported with columns `name,category,x,y,z`

### Requirement: Chance column is GUI-only
The system SHALL NOT add the spawn-chance column to CSV export. CSV export SHALL continue to write only `name,category,x,y,z`.

#### Scenario: Export while block filter active
- **WHEN** the user exports filtered results while a vending-machine block filter is active
- **THEN** the CSV contains the existing columns `name,category,x,y,z` and no chance column
