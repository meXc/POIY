# poi-preview Specification

## Purpose

Displays the 7 Days to Die prefab preview image for the currently selected results row below the world map, so users can see what a POI looks like without leaving the app.

## Requirements

### Requirement: Resolve prefab preview images from the game folder
The system SHALL locate `<game>/Data/Prefabs/POIs/<prefab_name>.jpg` by case-insensitive filename match, using the same game-root resolution as the POI block index (a selected `Localization.csv` install, the default Windows Steam install, or the first existing Linux default game install candidate). Only prefab POIs have preview images.

#### Scenario: Game install derived from selected localization file
- **WHEN** `Localization.csv` was loaded from `D:\7 Days To Die\Data\Config\Localization.csv` and the user selects the prefab `factory_01`
- **THEN** the system looks for `D:\7 Days To Die\Data\Prefabs\POIs\factory_01.jpg`

#### Scenario: Default Steam install used
- **WHEN** no localization path was selected and the default Windows Steam install of 7 Days To Die exists
- **THEN** the system looks for `factory_01.jpg` under that install's `Data\Prefabs\POIs` folder

#### Scenario: Default Steam install used on Linux
- **WHEN** no localization path was selected and the Linux snap Steam install of 7 Days To Die exists at `~/snap/steam/common/.local/share/Steam/steamapps/common/7 Days To Die`
- **THEN** the system looks for `factory_01.jpg` under `~/snap/steam/common/.local/share/Steam/steamapps/common/7 Days To Die/Data/Prefabs/POIs`

#### Scenario: Case difference in image filename
- **WHEN** the image file on disk is named `Factory_01.JPG` and the selected prefab is `factory_01`
- **THEN** the image is still found and displayed

### Requirement: Show preview for the selected row
The GUI SHALL display the preview image of the currently selected prefab result row in a bounded area below the world map, scaled to fit while preserving its aspect ratio, and SHALL update that preview immediately when the row selection changes.

#### Scenario: Select a prefab with a preview
- **WHEN** the user selects the row for `factory_01` and `factory_01.jpg` exists
- **THEN** that image appears below the map

#### Scenario: Change selection to another prefab
- **WHEN** the user selects a different prefab row with a different preview image
- **THEN** the previous image is replaced by the newly selected prefab's image

### Requirement: Clear preview when no image is available
When the selected row is not a prefab, its image file is missing or unreadable, or the game data folder cannot be found, the GUI SHALL clear any previous preview and show a clear "no preview" state without raising an error or disrupting other GUI features.

#### Scenario: Select a city or spawn row
- **WHEN** the user selects a city zone or spawn point row
- **THEN** no preview image is shown and the "no preview" state is displayed

#### Scenario: Prefab image missing
- **WHEN** the user selects a prefab whose `.jpg` does not exist in `Data\Prefabs\POIs`
- **THEN** no preview image is shown and the "no preview" state is displayed

#### Scenario: Image file corrupt or game folder unavailable
- **WHEN** the preview file cannot be decoded or no game install can be located
- **THEN** no error dialog is raised, the "no preview" state is displayed, and search, checkboxes, copy, and export keep working

### Requirement: Clear preview when the selected row disappears
The GUI SHALL clear the selected row and its preview when filtering, changing servers, or another action removes that row from the visible results.

#### Scenario: Search hides the selected row
- **WHEN** the user searches so the previously selected prefab is no longer listed
- **THEN** no preview image is shown

#### Scenario: Server changed
- **WHEN** the user selects a different server
- **THEN** no row is selected and no preview image is shown

### Requirement: Read-only preview access
The system SHALL only read preview image files under the game data folder and MUST NOT modify, move, or delete anything under the game install or saves root.

#### Scenario: Browsing several prefab previews
- **WHEN** the user selects multiple prefab rows in succession
- **THEN** no file in the game install or saves root is written or deleted
