# Spec Delta

## MODIFIED Requirements

### Requirement: Search POIs by name
The GUI SHALL filter the selected server's POI records by a case-insensitive substring of the POI raw name **or** its localized display name (when localization is available), applied as the user types, and SHALL show matching records with their display name (localized name when available, otherwise the raw name), category, and `x,y,z` position.

#### Scenario: Substring match
- **WHEN** the user types "army" into the search box
- **THEN** all POIs whose raw name contains "army" (e.g. `army_camp_07`) are listed with their coordinates

#### Scenario: Localized name match
- **WHEN** localized names are loaded and the user types a substring of a POI's localized display name
- **THEN** that POI is listed, shown with its localized display name

#### Scenario: No matches
- **WHEN** the user types a query with no matching POI
- **THEN** the result list is empty and no error is raised
