# poi-search-ui Specification

## Purpose

Defines the observable behavior of the POI Finder GUI: selecting a server, searching and filtering POI records, viewing results with coordinates, copying coordinates, and exporting filtered results.

## Requirements

### Requirement: Server selection
The GUI SHALL list all discovered servers (labeled per save-discovery) and SHALL show the POI index of the server the user selects.

#### Scenario: Server selected
- **WHEN** the user selects a server from the server list
- **THEN** the POI count for that server is shown and results become searchable

#### Scenario: No servers found
- **WHEN** the configured saves root contains no valid servers
- **THEN** the GUI shows an empty server list and a clear message, and remains usable

### Requirement: Search POIs by name
The GUI SHALL filter the selected server's POI records by a case-insensitive substring of the POI raw name **or** its localized display name (when localization is available), applied as the user types, and SHALL show matching records with their display name (localized name when available, otherwise the raw name), category, and `x,y,z` position. For city zones, the shown `x,y,z` position SHALL be the center of the zone area, computed from the zone corners.

#### Scenario: Substring match
- **WHEN** the user types "army" into the search box
- **THEN** all POIs whose raw name contains "army" (e.g. `army_camp_07`) are listed with their coordinates

#### Scenario: Localized name match
- **WHEN** localized names are loaded and the user types a substring of a POI's localized display name
- **THEN** that POI is listed, shown with its localized display name

#### Scenario: No matches
- **WHEN** the user types a query with no matching POI
- **THEN** the result list is empty and no error is raised

#### Scenario: City row shows zone center
- **WHEN** the results list the city "Rostock" from a zone with corners (1404,0,4707) and (2143,0,4022)
- **THEN** its `x,y,z` columns show (1773.5, 0, 4364.5), the center of the zone area

### Requirement: Filter by category
The GUI SHALL allow the user to restrict results to one or more POI categories (prefab, city, spawn) in combination with the name search.

#### Scenario: Category filter combined with search
- **WHEN** the user filters to category "city" and searches "ham"
- **THEN** only city zones matching "ham" (e.g. "Hamburg") are listed

### Requirement: Copy coordinate to clipboard
The GUI SHALL let the user copy a result's coordinate, and the copied text SHALL be in the form `x,y,z` so it can be pasted into the game's console command.

#### Scenario: Copy from a result row
- **WHEN** the user invokes copy on the result `army_camp_07` at (3177, 31, 3648)
- **THEN** the clipboard contains `3177,31,3648`

### Requirement: Export filtered results as CSV
The GUI SHALL let the user save the currently filtered results to a CSV file chosen by the user, with columns name, category, x, y, z.

#### Scenario: Export current results
- **WHEN** the user exports the current filtered results to a chosen file
- **THEN** the file contains one row per visible result with the columns name, category, x, y, z

#### Scenario: Export empty result set
- **WHEN** the user exports while no results are visible
- **THEN** the GUI reports there is nothing to export and writes no file

### Requirement: Read-only save access
The application SHALL only read game save files and MUST NOT modify, move, or delete anything under the saves root.

#### Scenario: Browsing a server
- **WHEN** the user searches and browses POIs of a server
- **THEN** no file under the saves root is written or deleted

### Requirement: Multiselect results with checkboxes
The GUI SHALL give each result row a checkbox, SHALL allow any combination of rows to be checked at the same time, and SHALL provide a way to clear all checks.

#### Scenario: Check multiple rows
- **WHEN** the user checks the boxes of three rows in the results table
- **THEN** all three rows stay checked and they are the elements selected for the map

#### Scenario: Keyboard toggle
- **WHEN** a row is selected and the user presses the space key in the results table
- **THEN** that row's checkbox toggles, same as clicking the box, and the map repaints

#### Scenario: Clear all checks
- **WHEN** the user invokes clear-all
- **THEN** no row is checked and no marker is drawn on the map

#### Scenario: Search change drops invisible checks
- **WHEN** the user narrows the search so a previously checked POI is no longer listed
- **THEN** that POI counts as unchecked: it is not drawn on the map, and it does not reappear when it becomes listed again

### Requirement: Show in-game coordinates column
The results table SHALL show, for each result row, an in-game coordinates column formatted `E/W x - N/S z`, where x and z are absolute values, x = 0 renders `E` and x < 0 renders `W`, z = 0 renders `N` and z < 0 renders `S`.

#### Scenario: Northeast coordinates
- **WHEN** a result at x=300, z=400 is listed
- **THEN** its coordinates column shows `E 300 - N 400`

#### Scenario: Southwest coordinates
- **WHEN** a result at x=-300, z=-400 is listed
- **THEN** its coordinates column shows `W 300 - S 400`

#### Scenario: Zero coordinates
- **WHEN** a result at x=0, z=0 is listed
- **THEN** its coordinates column shows `E 0 - N 0`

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

### Requirement: Chance column is GUI-only
The system SHALL NOT add the spawn-chance column to CSV export. CSV export SHALL continue to write only `name,category,x,y,z`.

#### Scenario: Export while block filter active
- **WHEN** the user exports filtered results while a vending-machine block filter is active
- **THEN** the CSV contains the existing columns `name,category,x,y,z` and no chance column
