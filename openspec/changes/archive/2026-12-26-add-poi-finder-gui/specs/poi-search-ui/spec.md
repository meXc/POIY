# Spec Delta

## Purpose

Defines the observable behavior of the POI Finder GUI: selecting a server, searching and filtering POI records, viewing results with coordinates, copying coordinates, and exporting filtered results.

## ADDED Requirements

### Requirement: Server selection
The GUI SHALL list all discovered servers (labeled per save-discovery) and SHALL show the POI index of the server the user selects.

#### Scenario: Server selected
- **WHEN** the user selects a server from the server list
- **THEN** the POI count for that server is shown and results become searchable

#### Scenario: No servers found
- **WHEN** the configured saves root contains no valid servers
- **THEN** the GUI shows an empty server list and a clear message, and remains usable

### Requirement: Search POIs by name
The GUI SHALL filter the selected server's POI records by a case-insensitive substring of the POI name, applied as the user types, and SHALL show matching records with name, category, and `x,y,z` position.

#### Scenario: Substring match
- **WHEN** the user types "army" into the search box
- **THEN** all POIs whose name contains "army" (e.g. `army_camp_07`) are listed with their coordinates

#### Scenario: No matches
- **WHEN** the user types a query with no matching POI
- **THEN** the result list is empty and no error is raised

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
