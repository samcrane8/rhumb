# flightplan-model Specification

## Purpose
TBD - created by archiving change flightplan-model. Update Purpose after archive.
## Requirements
### Requirement: Waypoint
The system SHALL provide a waypoint type that pairs a WGS-84 position (a `geo-primitives`
coordinate) with an optional string identifier and an optional altitude in feet.

#### Scenario: Named waypoint with altitude
- **WHEN** a waypoint is created from position (40.6398, −73.7789) with identifier "JFK" and altitude 13 feet
- **THEN** the waypoint exposes that position, the identifier "JFK", and altitude 13 feet

#### Scenario: Unnamed enroute waypoint
- **WHEN** a waypoint is created from a position with no identifier and no altitude
- **THEN** the waypoint is valid and its identifier and altitude are absent

### Requirement: Leg
The system SHALL provide a leg type representing a directed segment from an origin waypoint to
a destination waypoint, exposing the great-circle distance and initial bearing between them
computed via `geo-primitives`.

#### Scenario: Leg distance and bearing
- **WHEN** a leg is created from a waypoint at (0, 0) to a waypoint at (0, 10)
- **THEN** the leg distance equals the great-circle distance between the two positions
- **AND** the leg initial bearing is approximately 90 degrees

### Requirement: Route
The system SHALL provide a route type holding an ordered sequence of two or more waypoints,
SHALL reject a route with fewer than two waypoints, and SHALL expose the ordered legs between
consecutive waypoints and the total great-circle distance along the route.

#### Scenario: Route legs from waypoints
- **WHEN** a route is created from three waypoints A, B, C
- **THEN** the route yields two legs A→B and B→C in order

#### Scenario: Total distance is the sum of leg distances
- **WHEN** the total distance of a multi-waypoint route is requested
- **THEN** it equals the sum of the great-circle distances of its legs

#### Scenario: Route with a single waypoint is rejected
- **WHEN** a route is created from a single waypoint
- **THEN** the system raises a validation error and does not construct the route

### Requirement: Four-dimensional trajectory
The system SHALL provide a trajectory type consisting of an ordered sequence of trajectory
points, where each point carries a position, an altitude in feet, and a timezone-aware UTC
timestamp, and SHALL reject a trajectory point whose timestamp is not timezone-aware.

#### Scenario: Trajectory point carries 4D state
- **WHEN** a trajectory point is created with a position, altitude 35000 feet, and a timezone-aware UTC timestamp
- **THEN** the point exposes that position, altitude, and timestamp

#### Scenario: Naive timestamp rejected
- **WHEN** a trajectory point is created with a timestamp that has no timezone information
- **THEN** the system raises a validation error and does not construct the point

### Requirement: Flight context
The system SHALL provide a flight-context type carrying the planning inputs for a route:
aircraft type, payload, planned cruise level, and cost index.

#### Scenario: Flight context captures planning inputs
- **WHEN** a flight context is created with aircraft type "A320", a payload, a planned cruise level, and a cost index
- **THEN** the flight context exposes each of those inputs unchanged

### Requirement: Stable serialization
The system SHALL serialize every model type to and from JSON-compatible dictionaries that
include a schema version, such that deserializing a serialized value reproduces an equal value.

#### Scenario: Route round-trips through serialization
- **WHEN** a route is serialized to a dictionary and then deserialized
- **THEN** the resulting route equals the original route

#### Scenario: Serialized form carries a schema version
- **WHEN** any model value is serialized to a dictionary
- **THEN** the dictionary includes a schema-version field

