# Spec Delta

## ADDED Requirements

### Requirement: Show in-game coordinates column
The results table SHALL show, for each result row, an in-game coordinates column formatted `E/W x - N/S z`, where x and z are absolute values, x ≥ 0 renders `E` and x < 0 renders `W`, z ≥ 0 renders `N` and z < 0 renders `S`.

#### Scenario: Northeast coordinates
- **WHEN** a result at x=300, z=400 is listed
- **THEN** its coordinates column shows `E 300 - N 400`

#### Scenario: Southwest coordinates
- **WHEN** a result at x=-300, z=-400 is listed
- **THEN** its coordinates column shows `W 300 - S 400`

#### Scenario: Zero coordinates
- **WHEN** a result at x=0, z=0 is listed
- **THEN** its coordinates column shows `E 0 - N 0`
