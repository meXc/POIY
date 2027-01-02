# save-discovery Specification

## Purpose

Discovers 7 Days to Die server save folders under a configurable saves root and labels them for the user with the server address and world/game name, so the POI finder can show every locally hosted server.

## Requirements

### Requirement: Discover server save folders
The system SHALL scan the saves root directory and list every immediate subfolder that contains a `World` subfolder with at least one of `prefabs.xml`, `zones.json`, or `spawnpoints.xml` as a server save. Folders not matching this shape SHALL be ignored.

#### Scenario: Server folder detected
- **WHEN** the saves root contains a subfolder with `World/prefabs.xml`
- **THEN** that subfolder appears in the server list

#### Scenario: Non-save folder ignored
- **WHEN** a subfolder of the saves root contains no `World` subfolder
- **THEN** it is not listed as a server

#### Scenario: Empty saves root
- **WHEN** the saves root does not exist or contains no valid server folders
- **THEN** the system reports an empty server list without crashing

### Requirement: Configurable saves root
The system SHALL default the saves root to `%APPDATA%\7DaysToDie\SavesLocal` on Windows, to the first available Linux saves candidate on Linux (see `Linux default saves root candidates`), and SHALL let the user select a different root folder without restarting the application.

#### Scenario: Default root used
- **WHEN** the application starts on Windows and the user has not changed the root
- **THEN** the saves root is `%APPDATA%\7DaysToDie\SavesLocal`

#### Scenario: Custom root selected
- **WHEN** the user selects a new root folder
- **THEN** the server list is rebuilt from the new root

### Requirement: Label servers with address and world name
The system SHALL label each discovered server with the world name (`worldName`) and game name (`gameName`) from its `RemoteWorldInfo.xml` in front of the server address from its `hosts.txt`, formatted as `worldName (gameName) @ address`, and SHALL fall back to the folder name when both label sources in `RemoteWorldInfo.xml` are missing.

#### Scenario: Full label
- **WHEN** a server folder contains `hosts.txt` with `157.90.181.56:26928` and `RemoteWorldInfo.xml` with `worldName="spielundspass"` and `gameName="2026_06_29"`
- **THEN** the server is shown as `spielundspass (2026_06_29) @ 157.90.181.56:26928`

#### Scenario: Missing worldName
- **WHEN** `RemoteWorldInfo.xml` has `gameName` but no `worldName`
- **THEN** the server is shown as `gameName @ address` without empty parentheses

#### Scenario: Missing gameName
- **WHEN** `RemoteWorldInfo.xml` has `worldName` but no `gameName`
- **THEN** the server is shown as `worldName @ address`

#### Scenario: Missing hosts.txt
- **WHEN** a server folder has no `hosts.txt`
- **THEN** the server is listed with the folder name and an unknown address

#### Scenario: Unreadable RemoteWorldInfo.xml
- **WHEN** `RemoteWorldInfo.xml` is missing, malformed, or has neither `worldName` nor `gameName`
- **THEN** the server is listed with the folder name as the world label and parsing continues for other files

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
