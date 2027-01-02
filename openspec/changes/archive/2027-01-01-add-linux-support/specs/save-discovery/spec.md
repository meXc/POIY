# Spec Delta

## MODIFIED Requirements

### Requirement: Configurable saves root
The system SHALL default the saves root to `%APPDATA%\7DaysToDie\SavesLocal` on Windows, to the first available Linux saves candidate on Linux (see `Linux default saves root candidates`), and SHALL let the user select a different root folder without restarting the application.

#### Scenario: Default root used
- **WHEN** the application starts on Windows and the user has not changed the root
- **THEN** the saves root is `%APPDATA%\7DaysToDie\SavesLocal`

#### Scenario: Custom root selected
- **WHEN** the user selects a new root folder
- **THEN** the server list is rebuilt from the new root

## ADDED Requirements

### Requirement: Linux default saves root candidates
On Linux, the system SHALL check saves root candidates in this order and SHALL use the first existing directory: `~/snap/steam/common/.local/share/7DaysToDie/SavesLocal`, `$XDG_DATA_HOME/7DaysToDie/SavesLocal` (or `~/.local/share/7DaysToDie/SavesLocal` when unset), and `~/.var/app/com.valvesoftware.Steam/data/7DaysToDie/SavesLocal`. When none exist, the system SHALL fall back to the primary candidate without raising an error.

#### Scenario: Snap Steam saves folder exists
- **WHEN** running on Linux and `~/snap/steam/common/.local/share/7DaysToDie/SavesLocal` exists
- **THEN** that folder is used as the default saves root and its server folders are discovered

#### Scenario: Snap folder absent, XDG saves folder exists
- **WHEN** running on Linux, the snap Steam saves folder does not exist, and `$XDG_DATA_HOME/7DaysToDie/SavesLocal` exists
- **THEN** the XDG saves folder is used as the default saves root

#### Scenario: XDG_DATA_HOME unset
- **WHEN** running on Linux with `XDG_DATA_HOME` unset and `~/.local/share/7DaysToDie/SavesLocal` exists
- **THEN** `~/.local/share/7DaysToDie/SavesLocal` is used as the default saves root

#### Scenario: Flatpak saves folder exists
- **WHEN** running on Linux and only `~/.var/app/com.valvesoftware.Steam/data/7DaysToDie/SavesLocal` exists
- **THEN** that folder is used as the default saves root

#### Scenario: No Linux saves folder exists
- **WHEN** running on Linux and none of the candidate folders exist
- **THEN** the default saves root is `~/snap/steam/common/.local/share/7DaysToDie/SavesLocal` and the empty-root message is shown without crashing

#### Scenario: Explicit root overrides Linux discovery
- **WHEN** running on Linux with `--root <custom folder>`
- **THEN** the custom folder is used instead of the Linux candidate folders
