# Spec Delta

## MODIFIED Requirements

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

## ADDED Requirements

### Requirement: Linux localization prompt when no candidate file exists
On Linux, when no default candidate contains `Data/Config/Localization.csv`, the system SHALL behave the same as when the Windows default is missing: it SHALL prompt the user with "Please select 7D2D config data path" and SHALL disable localized search when the user cancels.

#### Scenario: No Linux localization file found and user cancels
- **WHEN** running on Linux with no default `Localization.csv` in any candidate game folder and the user cancels the path prompt
- **THEN** the message "no path selected, search by localised named disabled" is shown and raw-name search continues to work

#### Scenario: Explicit localization path overrides Linux discovery
- **WHEN** running on Linux with `--localization <path to Localization.csv>`
- **THEN** localization is loaded from that path without using candidate game folders
