# Spec Delta

## ADDED Requirements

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
