# poi-localization Specification

## Purpose

Locates, parses, and caches the game's `Localization.csv` so POI records can be searched and shown by their in-game localized names, including the startup path prompt and the disabled fallback when no localization path is given.

## Requirements

### Requirement: Default localization file location
The system SHALL default the localization file to `%ProgramFiles(x86)%\Steam\steamapps\common\7 Days To Die\Data\Config\Localization.csv` on Windows, and on Linux SHALL look for `Data\Config\Localization.csv` under the default Linux game install candidates in priority order (see `Linux default game install candidates`). The system SHALL use the first existing localization file automatically.

#### Scenario: Default file found
- **WHEN** the application starts on Windows and the default `Localization.csv` exists
- **THEN** localized names are available for search without prompting the user

#### Scenario: Default file found on Linux
- **WHEN** the application starts on Linux and `~/snap/steam/common/.local/share/Steam/steamapps/common/7 Days To Die/Data/Config/Localization.csv` exists
- **THEN** localized names are available for search without prompting the user

#### Scenario: Default file found in second Linux candidate
- **WHEN** the application starts on Linux, the snap Steam game folder does not exist, and `$XDG_DATA_HOME/Steam/steamapps/common/7 Days To Die/Data/Config/Localization.csv` (or `~/.local/share/Steam/steamapps/common/7 Days To Die/Data/Config/Localization.csv` when `XDG_DATA_HOME` is unset) exists
- **THEN** that `Localization.csv` is used without prompting the user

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

### Requirement: Linux localization prompt when no candidate file exists
On Linux, when no default candidate contains `Data/Config/Localization.csv`, the system SHALL behave the same as when the Windows default is missing: it SHALL prompt the user with "Please select 7D2D config data path" and SHALL disable localized search when the user cancels.

#### Scenario: No Linux localization file found and user cancels
- **WHEN** running on Linux with no default `Localization.csv` in any candidate game folder and the user cancels the path prompt
- **THEN** the message "no path selected, search by localised named disabled" is shown and raw-name search continues to work

#### Scenario: Explicit localization path overrides Linux discovery
- **WHEN** running on Linux with `--localization <path to Localization.csv>`
- **THEN** localization is loaded from that path without using candidate game folders
