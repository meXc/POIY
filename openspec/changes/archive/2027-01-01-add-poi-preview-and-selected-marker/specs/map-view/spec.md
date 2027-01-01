# Spec Delta

## MODIFIED Requirements

### Requirement: Draw only selected elements
The map SHALL draw elements (markers, city border rectangles, name labels) only for POIs the user has checked and for the currently selected result row, and SHALL update immediately when a POI is checked, unchecked, or selected.

#### Scenario: Check a POI
- **WHEN** the user checks the box of a POI in the results
- **THEN** a marker for that POI appears at its mapped position on the map, with its name label next to it

#### Scenario: Uncheck a POI
- **WHEN** the user unchecks a POI that was drawn on the map
- **THEN** its marker, any border rectangle, and its label are removed from the map, unless it is the currently selected row

#### Scenario: Filter change keeps selection sane
- **WHEN** the user searches, filters, changes server, and the checked POI is no longer listed
- **THEN** that POI is no longer drawn on the map

#### Scenario: Select an unchecked row
- **WHEN** the user selects an unchecked row in the results
- **THEN** that POI's marker appears on the map in addition to the markers of all checked POIs

#### Scenario: Selection removed by filtering
- **WHEN** filters or a server change remove the selected row from the results
- **THEN** that row is no longer highlighted on the map

### Requirement: City zone border rectangle
When a city zone POI is checked or is the currently selected row, the map SHALL draw a rectangle outline connecting the zone's two corner positions, mapped to pixels with the same mapping as markers (top of image = +Z North), in addition to the center marker.

#### Scenario: City checked shows borders and center
- **WHEN** the user checks a city zone whose corners are (1404, 0, 4707) and (2143, 0, 4022)
- **THEN** the map draws a rectangle whose corners sit at the pixel positions of the two zone corners and a center marker at the zone center

#### Scenario: City unchecked removes rectangle
- **WHEN** the user unchecks a city that was drawn with a border rectangle and it is not the selected row
- **THEN** both the rectangle and the center marker are removed from the map

#### Scenario: Rectangle outside visible map
- **WHEN** part of a city's rectangle falls outside the displayed map image
- **THEN** the rectangle is clipped at the image edge and the visible part renders correctly

#### Scenario: Selected city not checked
- **WHEN** the user selects an unchecked city zone row
- **THEN** its corner rectangle and center marker are drawn with the selected-row highlight outline

### Requirement: Name labels next to markers
Every checked or currently selected POI on the map SHALL show its display name (localized name when available, raw name otherwise) once as a label next to its marker. For a city, the label is drawn next to the center marker.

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
- **WHEN** the user unchecks a labeled POI that is not the selected row
- **THEN** its label is removed from the map

#### Scenario: Selected unchecked row label
- **WHEN** the user selects an unchecked row
- **THEN** one label with that POI's display name appears next to its highlighted marker

#### Scenario: Checked and selected row has one label
- **WHEN** the selected row is also checked
- **THEN** its display name appears once next to its marker

## ADDED Requirements

### Requirement: Distinct outline for the selected row
The map SHALL draw the currently selected result row with a highlight outline distinct from the outline used for checked-only markers, keeping the category fill color. When the selected row is also checked, its marker SHALL be drawn once with the highlight outline rather than duplicated. The map legend SHALL identify the selected-row highlight.

#### Scenario: Selected row gets a different outline
- **WHEN** the user selects a row while other rows are checked
- **THEN** the selected row's marker has a visually distinct highlight outline and the checked markers keep their normal outline

#### Scenario: Select a checked row
- **WHEN** the user selects a row that is already checked
- **THEN** a single marker is drawn at that position with the highlight outline, and all other checked markers are unchanged

#### Scenario: Clear the selection
- **WHEN** the user clears the row selection while the row stays checked
- **THEN** that marker returns to the normal checked outline
