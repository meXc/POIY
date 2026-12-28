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
The results table SHALL show, for each result row, an in-game coordinates column formatted `E/W x - N/S z`, where x and z are absolute values, x ≥ 0 renders `E` and x < 0 renders `W`, z ≥ 0 renders `N` and z < 0 renders `S`.

#### Scenario: Northeast coordinates
- **WHEN** a result at x=300, z=400 is listed
- **THEN** its coordinates column shows `E 300 - N 400`

#### Scenario: Southwest coordinates
- **WHEN** a result at x=-300, z=-400 is listed
- **THEN** its coordinates column shows `W 300 - S 400`

#### Scenario: Zero coordinates
- **WHEN** a result at x=0, z=0 is listed
- **THEN** its coordinates column shows `E 0 - N 0`
