# Spec Delta

## MODIFIED Requirements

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
