## 1. Package setup

- [x] 1.1 Create the `rhumb/model/` package with a public `__init__` exporting all model types
- [x] 1.2 Define a module-level `SCHEMA_VERSION` constant for serialization

## 2. Waypoint & Leg

- [x] 2.1 Implement `Waypoint` (wraps a `geo-primitives` `Coordinate`, optional identifier, optional altitude in feet)
- [x] 2.2 Implement `Leg` (origin/destination waypoints; `distance` and `initial_bearing` derived via `geo-primitives`)

## 3. Route

- [x] 3.1 Implement `Route` holding an ordered list of waypoints with validation (>= 2 waypoints)
- [x] 3.2 Expose ordered `legs` (consecutive waypoint pairs) and `total_distance`

## 4. Trajectory & Flight context

- [x] 4.1 Implement `TrajectoryPoint` (position, altitude in feet, timezone-aware UTC timestamp) with tz-aware validation
- [x] 4.2 Implement `Trajectory` as an ordered sequence of trajectory points
- [x] 4.3 Implement `FlightContext` (aircraft type, payload, planned cruise level, cost index)

## 5. Serialization

- [x] 5.1 Add `to_dict`/`from_dict` to every model type, embedding `SCHEMA_VERSION`
- [x] 5.2 Serialize coordinates as `[lat, lon]`; re-derive distances rather than persisting them

## 6. Tests & validation

- [x] 6.1 Write tests covering every scenario in `specs/flightplan-model/spec.md`
- [x] 6.2 Add round-trip tests (`from_dict(to_dict(x)) == x`) for each type
- [x] 6.3 Add validation tests: single-waypoint route rejected, naive timestamp rejected
- [x] 6.4 Run `openspec validate flightplan-model` and confirm the change passes
