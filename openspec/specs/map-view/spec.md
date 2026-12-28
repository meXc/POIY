# map-view Specification

## Purpose

Shows the selected server's world map (biomes.png) in the GUI and draws markers for the POIs the user selects, positioned correctly using the world size from map_info.xml.

## Requirements

### Requirement: Render the server world map
The GUI SHALL show, for the selected server, the map image from `World/biomes.png` in a map panel on the side of the results, scaled to fit the panel.

#### Scenario: Map shown for selected server
- **WHEN** the user selects a server that has `World/biomes.png`
- **THEN** the map panel displays that image

#### Scenario: Map image missing
- **WHEN** the selected server has no `World/biomes.png`
- **THEN** the map panel shows a clear message that no map is available and the rest of the GUI keeps working

### Requirement: World size from HeightMapSize
The system SHALL read `HeightMapSize` (x,z) from `World/map_info.xml` and use it as the world extent, whose center (0, 0) is the center of the map image, with the top of the image being North (+Z), the bottom South (−Z), West (−X) on the left and East (+X) on the right, when mapping POI world coordinates to map pixels.

#### Scenario: Coordinate to pixel mapping
- **WHEN** a POI at world position (x, z) is drawn on a map of size `HeightMapSize` (X, Z)
- **THEN** its marker appears at pixel `((x + X/2) / X * image_width, (Z/2 - z) / Z * image_height)` on the displayed image

#### Scenario: World center maps to map center
- **WHEN** a POI at world position (0, 0) is drawn
- **THEN** its marker appears at the center pixel of the map image

#### Scenario: Northern POI drawn in the upper half
- **WHEN** a POI with a positive z is drawn
- **THEN** its marker appears above the center row of the map image (pixel row less than the center)

#### Scenario: map_info.xml missing or unusable
- **WHEN** the selected server has no `World/map_info.xml` with a valid `HeightMapSize`
- **THEN** the map panel shows a clear message that positions cannot be placed and draws no markers, and the rest of the GUI keeps working

### Requirement: Draw only selected elements
The map SHALL draw elements (markers, city border rectangles, name labels) only for POIs the user has checked, and SHALL update immediately when a POI is checked or unchecked.

#### Scenario: Check a POI
- **WHEN** the user checks the box of a POI in the results
- **THEN** a marker for that POI appears at its mapped position on the map, with its name label next to it

#### Scenario: Uncheck a POI
- **WHEN** the user unchecks a POI that was drawn on the map
- **THEN** its marker, any border rectangle, and its label are removed from the map

#### Scenario: Filter change keeps selection sane
- **WHEN** the user searches, filters, changes server, and the checked POI is no longer listed
- **THEN** that POI is no longer drawn on the map

### Requirement: Markers distinguish categories
The map SHALL color-code markers per POI category (prefab, city, spawn) so the user can tell categories apart.

#### Scenario: Mixed categories drawn
- **WHEN** the user checks a prefab and a city POI
- **THEN** their markers appear in the two distinct category colors

### Requirement: Read-only map files
The map view SHALL only read `biomes.png` and `map_info.xml` and MUST NOT modify, move, or delete anything under the saves root.

#### Scenario: Rendering a map
- **WHEN** the user browses maps of several servers
- **THEN** no file under the saves root is written or deleted

### Requirement: City zone border rectangle
When a city zone POI is checked, the map SHALL draw a rectangle outline connecting the zone's two corner positions, mapped to pixels with the same mapping as markers (top of image = +Z North), in addition to the center marker.

#### Scenario: City checked shows borders and center
- **WHEN** the user checks a city zone whose corners are (1404, 0, 4707) and (2143, 0, 4022)
- **THEN** the map draws a rectangle whose corners sit at the pixel positions of the two zone corners and a center marker at the zone center

#### Scenario: City unchecked removes rectangle
- **WHEN** the user unchecks a city that was drawn with a border rectangle
- **THEN** both the rectangle and the center marker are removed from the map

#### Scenario: Rectangle outside visible map
- **WHEN** part of a city's rectangle falls outside the displayed map image
- **THEN** the rectangle is clipped at the image edge and the visible part renders correctly

### Requirement: Name labels next to markers
Every checked POI on the map SHALL show its display name (localized name when available, raw name otherwise) as a label next to its marker. For a city, the label is drawn next to the center marker.

#### Scenario: Prefab label
- **WHEN** the user checks the prefab `army_camp_07`
- **THEN** a label with the name `army_camp_07` appears next to its marker

#### Scenario: City label
- **WHEN** the user checks the city "Rostock"
- **THEN** a label "Rostock" appears next to the center marker inside the rectangle

#### Scenario: Localized label
- **WHEN** localized names are loaded and a checked POI has a localized display name
- **THEN** its label shows the localized display name

#### Scenario: Label removed on uncheck
- **WHEN** the user unchecks a labeled POI
- **THEN** its label is removed from the map
