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
The system SHALL default the saves root to `%APPDATA%\7DaysToDie\SavesLocal` on Windows and SHALL let the user select a different root folder (such as the `example/SavesLocal` fixture) without restarting the application.

#### Scenario: Default root used
- **WHEN** the application starts and the user has not changed the root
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
