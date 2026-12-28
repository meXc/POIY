# Spec Delta

## ADDED Requirements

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

## MODIFIED Requirements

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
