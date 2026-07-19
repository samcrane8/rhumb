# geo-primitives Specification

## Purpose
TBD - created by archiving change geo-primitives. Update Purpose after archive.
## Requirements
### Requirement: Coordinate representation and validation
The system SHALL provide a coordinate type expressed as latitude and longitude in decimal
degrees on the WGS-84 datum, and SHALL reject coordinates whose latitude is outside
[−90, 90] or whose longitude is outside [−180, 180].

#### Scenario: Valid coordinate accepted
- **WHEN** a coordinate is created with latitude 40.0 and longitude −73.0
- **THEN** the coordinate is constructed with latitude 40.0 and longitude −73.0 in decimal degrees

#### Scenario: Out-of-range latitude rejected
- **WHEN** a coordinate is created with latitude 91.0
- **THEN** the system raises a validation error and does not construct the coordinate

#### Scenario: Out-of-range longitude rejected
- **WHEN** a coordinate is created with longitude 181.0
- **THEN** the system raises a validation error and does not construct the coordinate

### Requirement: Great-circle distance
The system SHALL compute the great-circle distance between two coordinates on a spherical
earth using the WGS-84 mean radius, returning the distance in nautical miles with
kilometer and meter accessors, accurate to within 0.5% of published reference values.

#### Scenario: Distance between two coordinates
- **WHEN** the great-circle distance is requested between JFK (40.6398, −73.7789) and LHR (51.4706, −0.4619)
- **THEN** the result is approximately 3000 nautical miles, within 0.5% of the reference value

#### Scenario: Zero distance for identical coordinates
- **WHEN** the great-circle distance is requested between a coordinate and itself
- **THEN** the result is 0

#### Scenario: Antimeridian crossing
- **WHEN** the great-circle distance is requested between (0, 170) and (0, −170)
- **THEN** the result corresponds to a 20-degree separation (approximately 1200 nautical miles), not a 340-degree separation

### Requirement: Great-circle bearing
The system SHALL compute the initial and final bearings of the great-circle path between two
coordinates, expressed in degrees true in the range [0, 360).

#### Scenario: Due-east initial bearing near the equator
- **WHEN** the initial bearing is requested from (0, 0) to (0, 10)
- **THEN** the bearing is approximately 90 degrees

#### Scenario: Due-north bearing along a meridian
- **WHEN** the initial bearing is requested from (0, 0) to (10, 0)
- **THEN** the bearing is approximately 0 degrees

### Requirement: Great-circle intermediate points
The system SHALL compute an intermediate point along the great-circle path between two
coordinates at a given fraction of the total distance, where fraction 0 returns the origin
and fraction 1 returns the destination.

#### Scenario: Midpoint at half the distance
- **WHEN** an intermediate point at fraction 0.5 is requested between (0, 0) and (0, 10)
- **THEN** the returned coordinate is approximately (0, 5)

#### Scenario: Endpoints at fractions 0 and 1
- **WHEN** intermediate points at fraction 0 and fraction 1 are requested between two coordinates
- **THEN** fraction 0 returns the origin coordinate and fraction 1 returns the destination coordinate

### Requirement: Destination point from bearing and distance
The system SHALL compute the destination coordinate reached by travelling a given distance
along a given initial great-circle bearing from a starting coordinate.

#### Scenario: Travel east from the equator
- **WHEN** a destination is requested from (0, 0) travelling 600 nautical miles on bearing 90 degrees
- **THEN** the returned coordinate has latitude approximately 0 and longitude approximately 10

### Requirement: Rhumb-line distance and bearing
The system SHALL compute the rhumb-line (constant-bearing) distance and constant bearing
between two coordinates, handling the east–west (constant-latitude) and meridian
(constant-longitude) special cases without error.

#### Scenario: Rhumb distance differs from great-circle at high latitude
- **WHEN** the rhumb-line distance is requested between two coordinates at 60 degrees latitude separated in longitude
- **THEN** the rhumb-line distance is greater than or equal to the great-circle distance between the same coordinates

#### Scenario: Constant-latitude rhumb line
- **WHEN** the rhumb-line bearing is requested between (10, 0) and (10, 20)
- **THEN** the bearing is approximately 90 degrees

#### Scenario: Meridian rhumb line
- **WHEN** the rhumb-line bearing is requested between (0, 5) and (10, 5)
- **THEN** the bearing is approximately 0 degrees

### Requirement: Cross-track and along-track distance
The system SHALL compute the cross-track distance (signed perpendicular deviation) and
along-track distance of a point relative to the great-circle path defined by a start and end
coordinate.

#### Scenario: Point on the path has zero cross-track distance
- **WHEN** the cross-track distance is requested for a point lying on the great-circle path between (0, 0) and (0, 20)
- **THEN** the cross-track distance is approximately 0

#### Scenario: Point off the path has non-zero cross-track distance
- **WHEN** the cross-track distance is requested for the point (1, 10) relative to the path from (0, 0) to (0, 20)
- **THEN** the cross-track distance is non-zero, and its sign indicates the side of the path the point lies on

