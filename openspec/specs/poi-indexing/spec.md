# poi-indexing Specification

## Purpose

Parses the 7 Days to Die save data of a server (`prefabs.xml`, `zones.json`, `spawnpoints.xml`) into searchable POI records with name, category, and world coordinates, caching per-server results so lookups are fast.

## Requirements

### Requirement: Extract prefab POIs
The system SHALL parse `World/prefabs.xml` and create one POI record per prefab entry with its name, position `x,y,z`, rotation, and category "prefab".

#### Scenario: Prefab parsed
- **WHEN** `prefabs.xml` contains `<decoration type="model" name="army_camp_07" position="3177,31,3648" rotation="0" />`
- **THEN** a POI record exists with name `army_camp_07`, position (3177, 31, 3648), and category "prefab"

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

### Requirement: Extract spawn points
The system SHALL parse `World/spawnpoints.xml` and create one POI record per spawnpoint with name "spawnpoint", category "spawn", and its position.

#### Scenario: Spawn point parsed
- **WHEN** `spawnpoints.xml` contains a spawnpoint at position `-2865,47.7317,-2265`
- **THEN** a POI record exists with category "spawn" and position (-2865, 47.7317, -2265)

### Requirement: Per-server index cache
The system SHALL cache the parsed POI index per server and SHALL rebuild the cache when a source file is modified after the cache was built.

#### Scenario: Cache reused
- **WHEN** the user selects the same server twice without any source file changing
- **THEN** the cached index is used without re-parsing the files

#### Scenario: Cache refreshed on change
- **WHEN** `prefabs.xml` is modified after the index was cached
- **THEN** the index is rebuilt to include the new entries

### Requirement: Tolerate missing and malformed files
The system SHALL produce records from the files that can be parsed and report skipped files with a reason; it MUST NOT fail the whole server index because one file is missing, malformed, or unreadable.

#### Scenario: Missing prefabs.xml
- **WHEN** a server has no `prefabs.xml` but valid `zones.json`
- **THEN** city POIs are indexed and the missing prefab file is reported

#### Scenario: Malformed zones.json
- **WHEN** `zones.json` is not valid JSON
- **THEN** a parse error for that file is reported and POIs from the other files are still indexed
