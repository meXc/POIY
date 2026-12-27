# Spec Delta

## Purpose

Discovers 7 Days to Die server save folders under a configurable saves root and labels them for the user with the server address and world/game name, so the POI finder can show every locally hosted server.

## ADDED Requirements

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
The system SHALL default the saves root to `%APPDATA%\7DaysToDie\Saves` on Windows and SHALL let the user select a different root folder (such as the `example/SavesLocal` fixture) without restarting the application.

#### Scenario: Default root used
- **WHEN** the application starts and the user has not changed the root
- **THEN** the saves root is `%APPDATA%\7DaysToDie\Saves`

#### Scenario: Custom root selected
- **WHEN** the user selects a new root folder
- **THEN** the server list is rebuilt from the new root

### Requirement: Label servers with address and world name
The system SHALL label each discovered server with the server address from its `hosts.txt` and the world/game name from its `RemoteWorldInfo.xml` when those files exist, and SHALL fall back to the folder name when a label source is missing.

#### Scenario: Full label
- **WHEN** a server folder contains `hosts.txt` with `157.90.181.56:26928` and `RemoteWorldInfo.xml` with `gameName="2026_06_29"`
- **THEN** the server is shown with that address and game name

#### Scenario: Missing hosts.txt
- **WHEN** a server folder has no `hosts.txt`
- **THEN** the server is listed with the folder name and an unknown address

#### Scenario: Unreadable RemoteWorldInfo.xml
- **WHEN** `RemoteWorldInfo.xml` is missing or malformed
- **THEN** the server is listed with the folder name as the world label and parsing continues for other files
