# Spec Delta

## MODIFIED Requirements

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
