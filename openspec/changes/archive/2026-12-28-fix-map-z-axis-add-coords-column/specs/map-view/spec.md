# Spec Delta

## MODIFIED Requirements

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
