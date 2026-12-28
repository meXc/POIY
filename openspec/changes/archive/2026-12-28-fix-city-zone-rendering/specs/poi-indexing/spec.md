# Spec Delta

## MODIFIED Requirements

### Requirement: Extract city zones
The system SHALL parse `World/zones.json` and create one POI record per zone with its display name, category "city", a position derived from the zone corners (center point), and the zone's `Corner1` and `Corner2` bounds, where zones marked not active are skipped.

#### Scenario: City zone parsed
- **WHEN** `zones.json` contains an active zone named "Rostock" with corners (1404,0,4707) and (2143,0,4022)
- **THEN** a POI record exists with name "Rostock", category "city", and position at the corner center

#### Scenario: Zone corners stored
- **WHEN** `zones.json` contains an active zone named "Rostock" with corners (1404,0,4707) and (2143,0,4022)
- **THEN** the POI record carries both corner positions (1404,0,4707) and (2143,0,4022)

#### Scenario: Inactive zone skipped
- **WHEN** a zone entry has `Active: false`
- **THEN** no POI record is created for it

#### Scenario: Prefab records have no corners
- **WHEN** a POI record comes from `prefabs.xml` or `spawnpoints.xml`
- **THEN** the record has no zone bounds (prefab and spawn records are point-only)
