# Spec Delta

## MODIFIED Requirements

### Requirement: Discover prefab block files
The system SHALL locate `.blocks.nim` files under `Data/Prefabs`, derived from the selected `Localization.csv`'s game root when present, otherwise from the default Steam installation on Windows or the first existing Linux game install candidate (see `Linux default game install candidates`). Nested subdirectories SHALL be included. The system SHALL also read `Data/Config/blockplaceholders.xml` from the same game root when present.

#### Scenario: Default game installation used
- **WHEN** no localization-derived prefab directory exists and the default Windows Steam game path contains `Data/Prefabs` with `.blocks.nim` files
- **THEN** those files are discovered for indexing without prompting the user

#### Scenario: Default game installation used on Linux
- **WHEN** no localization-derived prefab directory exists and `~/snap/steam/common/.local/share/Steam/steamapps/common/7 Days To Die/Data/Prefabs` contains `.blocks.nim` files
- **THEN** those files are discovered for indexing without prompting the user

#### Scenario: Selected localization path provides game directory
- **WHEN** the user selects `<game>/Data/Config/Localization.csv` and `<game>/Data/Prefabs` exists
- **THEN** `<game>/Data/Prefabs` is used as the block scan root

#### Scenario: Placeholder config discovered from game root
- **WHEN** the selected localization path, default Windows Steam game path, or default Linux game candidate yields a game root containing `Data/Config/blockplaceholders.xml`
- **THEN** that file is used to resolve vending-machine placeholder spawns

#### Scenario: Prefab directory missing
- **WHEN** neither the default game path nor the selected localization path yields a `Data/Prefabs` directory
- **THEN** the block index is empty and the application remains usable

## ADDED Requirements

### Requirement: Linux default game install candidates
On Linux, the system SHALL check game install roots in priority order — snap Steam, `$XDG_DATA_HOME` (or `~/.local/share`) Steam, `~/.steam/steam`, and Flatpak Steam — and SHALL use the first one containing a `Data` directory. When no candidate contains `Data`, the system SHALL return no default game root without raising an error.

#### Scenario: Candidate priority order
- **WHEN** running on Linux with multiple Steam game installs present
- **THEN** the system checks `~/snap/steam/common/.local/share/Steam/steamapps/common/7 Days To Die`, `$XDG_DATA_HOME/Steam/steamapps/common/7 Days To Die` (or `~/.local/share/Steam/steamapps/common/7 Days To Die` when unset), `~/.steam/steam/steamapps/common/7 Days To Die`, and `~/.var/app/com.valvesoftware.Steam/.local/share/Steam/steamapps/common/7 Days To Die` in that order

#### Scenario: Snap Steam game install found
- **WHEN** running on Linux and `~/snap/steam/common/.local/share/Steam/steamapps/common/7 Days To Die/Data` exists
- **THEN** that game root is used for `Data/Prefabs` and `Data/Config/blockplaceholders.xml`

#### Scenario: Snap Steam absent, standard XDG Steam install found
- **WHEN** running on Linux, the snap Steam game folder has no `Data` directory, and `$XDG_DATA_HOME/Steam/steamapps/common/7 Days To Die/Data` exists
- **THEN** the XDG Steam game root is used for prefab and placeholder data

#### Scenario: XDG_DATA_HOME unset
- **WHEN** running on Linux with `XDG_DATA_HOME` unset and `~/.local/share/Steam/steamapps/common/7 Days To Die/Data` exists
- **THEN** that game root is used for prefab and placeholder data

#### Scenario: Steam symlink or Flatpak install found
- **WHEN** running on Linux and only `~/.steam/steam/steamapps/common/7 Days To Die/Data` or `~/.var/app/com.valvesoftware.Steam/.local/share/Steam/steamapps/common/7 Days To Die/Data` exists
- **THEN** that game root is used for prefab and placeholder data

#### Scenario: No Linux game install found
- **WHEN** running on Linux and no candidate contains a `Data` directory
- **THEN** no default game root is resolved, the block index stays empty, and the application remains usable
