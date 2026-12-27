# Spec Delta

## ADDED Requirements

### Requirement: Multiselect results with checkboxes
The GUI SHALL give each result row a checkbox, SHALL allow any combination of rows to be checked at the same time, and SHALL provide a way to clear all checks.

#### Scenario: Check multiple rows
- **WHEN** the user checks the boxes of three rows in the results table
- **THEN** all three rows stay checked and they are the elements selected for the map

#### Scenario: Keyboard toggle
- **WHEN** a row is selected and the user presses the space key in the results table
- **THEN** that row's checkbox toggles, same as clicking the box, and the map repaints

#### Scenario: Clear all checks
- **WHEN** the user invokes clear-all
- **THEN** no row is checked and no marker is drawn on the map

#### Scenario: Search change drops invisible checks
- **WHEN** the user narrows the search so a previously checked POI is no longer listed
- **THEN** that POI counts as unchecked: it is not drawn on the map, and it does not reappear when it becomes listed again
