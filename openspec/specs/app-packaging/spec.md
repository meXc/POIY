# app-packaging Specification

## Purpose

Defines how the POI Finder is packaged into a self-contained single-file Windows executable and what observable behavior the packaged executable must preserve.

## Requirements

### Requirement: Single-file executable build
The project SHALL provide a reproducible build that produces one self-contained Windows executable file named `POIFinder.exe` containing the POI Finder application.

#### Scenario: Build succeeds
- **WHEN** the build script is run from the repo root with the workspace dependencies installed
- **THEN** exactly one executable file `POIFinder.exe` is produced and the build exits successfully

#### Scenario: Build is reproducible
- **WHEN** the build script is run twice from a clean checkout
- **THEN** the same flags, entry point, and output location are used both times

### Requirement: Runs without Python installed
The packaged executable SHALL run on a Windows machine that has no Python, uv, or project files installed, and SHALL include all application code needed to start.

#### Scenario: Launch on a clean machine
- **WHEN** `POIFinder.exe` is launched on a machine without Python
- **THEN** the application starts and shows the server list for the configured saves root

### Requirement: Packaged behavior matches source app
The packaged executable SHALL preserve the application's observable behavior: `--root` and `--localization` flags, `--list` smoke mode, the startup localization flow (default Steam path, path prompt "Please select 7D2D config data path" when missing, cancel → "no path selected, search by localised named disabled"), and read-only save access.

#### Scenario: Flags work in the executable
- **WHEN** `POIFinder.exe --root <saves> --list` is run
- **THEN** it prints the discovered servers and exits with the same success behavior as running from source

#### Scenario: Localization flow preserved
- **WHEN** the packaged executable starts with the default localization path missing
- **THEN** it shows the same path prompt and cancel behavior as the source app

### Requirement: Packaged Pillow image rendering
The packaged executable SHALL include the Pillow/Tkinter image bridge needed to display images, so selecting a server renders `World/biomes.png` and selecting a prefab with a `.jpg` preview displays that preview without import errors or crashing the GUI.

#### Scenario: Server selection renders the world map in the frozen executable
- **WHEN** a user selects a server with `World/biomes.png` in the packaged executable
- **THEN** the map panel displays the image and no `ModuleNotFoundError` or Tkinter callback exception occurs

#### Scenario: Prefab selection renders the preview in the frozen executable
- **WHEN** a user selects a prefab row whose `.jpg` preview exists in the packaged executable
- **THEN** the preview appears below the map and search, checkboxes, copy, and export keep working

#### Scenario: Both committed build definitions produce working image support
- **WHEN** the executable is built via `POIFinder.spec` or via `build.ps1`
- **THEN** both packaged executables satisfy the server map and prefab preview rendering scenarios above
