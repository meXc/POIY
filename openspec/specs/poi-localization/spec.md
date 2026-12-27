# poi-localization Specification

## Purpose

Locates, parses, and caches the game's `Localization.csv` so POI records can be searched and shown by their in-game localized names, including the startup path prompt and the disabled fallback when no localization path is given.

## Requirements

### Requirement: Default localization file location
The system SHALL default the localization file to `%ProgramFiles(x86)%\Steam\steamapps\common\7 Days To Die\Data\Config\Localization.csv` and SHALL use it whenever that file exists.

#### Scenario: Default file found
- **WHEN** the application starts and the default `Localization.csv` exists
- **THEN** localized names are available for search without prompting the user

### Requirement: Prompt for path when default missing
When the default localization file is not found at startup, the application SHALL prompt the user with the message "Please select 7D2D config data path" and SHALL accept the path the user selects.

#### Scenario: Default missing, user selects path
- **WHEN** the default `Localization.csv` is missing and the user selects a valid `Localization.csv` via the prompt
- **THEN** localized names are loaded from the selected path

### Requirement: Disable localized search when no path is given
When the user presses cancel or gives no path, the application SHALL show "no path selected, search by localised named disabled", SHALL disable searching by localized names, and SHALL keep searching by raw POI names working.

#### Scenario: Cancel pressed
- **WHEN** the user presses cancel on the path prompt
- **THEN** the message "no path selected, search by localised named disabled" is shown, localized-name search is disabled, and raw-name search continues to work

#### Scenario: Localization disabled state
- **WHEN** localized search is disabled and the user searches a raw prefab name
- **THEN** matching POIs are listed with their raw names

### Requirement: Parse localized names
The system SHALL map each POI prefab name to its localized display name using the real `Localization.csv` layout — the first column (`Key`) as key and the seventh column (`english`) as the display name — SHALL skip the header row and rows that are too short or have an empty display name, and SHALL report unreadable or invalid files with a reason without failing the POI index.

#### Scenario: Prefab name mapped
- **WHEN** `Localization.csv` has the row `army_camp_07,POI,POIName,,x,x,Fort Rush,...`
- **THEN** searching for `Fort Rush` finds the `army_camp_07` POI

#### Scenario: Header row skipped
- **WHEN** `Localization.csv` starts with the `Key,File,Type,...` header row
- **THEN** the header is not mapped as a POI name

#### Scenario: Invalid Localization.csv
- **WHEN** the chosen `Localization.csv` is missing, unreadable, or has no usable rows
- **THEN** the application reports the file issue, localized search stays disabled, and raw-name search keeps working
