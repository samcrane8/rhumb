## 1. Project & package setup

- [x] 1.1 Initialize the Python package (`pyproject.toml`, `rhumb/` package, Python 3.11+, no runtime deps beyond the standard library)
- [x] 1.2 Create the `rhumb/geo/` module and public `__init__` exports
- [x] 1.3 Add test tooling (pytest) and a `tests/` layout; wire a `make test` / project script

## 2. Coordinate type

- [x] 2.1 Implement the `Coordinate` type (latitude, longitude in decimal degrees, WGS-84)
- [x] 2.2 Add range validation for latitude [−90, 90] and longitude [−180, 180]
- [x] 2.3 Define shared constants (WGS-84 mean radius) and unit conversions (nm/km/m, deg/rad)

## 3. Great-circle functions

- [x] 3.1 Implement `great_circle_distance` returning nautical miles with km/m accessors
- [x] 3.2 Implement `initial_bearing` and `final_bearing` (degrees true, [0, 360))
- [x] 3.3 Implement `intermediate_point` at a fraction of the path (fraction 0 → origin, 1 → destination)
- [x] 3.4 Implement `destination_point` from start, bearing, and distance
- [x] 3.5 Normalize longitude differences to [−180, 180] for antimeridian correctness

## 4. Rhumb-line functions

- [x] 4.1 Implement `rhumb_distance` (constant bearing)
- [x] 4.2 Implement `rhumb_bearing`
- [x] 4.3 Handle constant-latitude (east–west) and meridian special cases explicitly

## 5. Cross-track / along-track

- [x] 5.1 Implement `cross_track_distance` (signed perpendicular deviation)
- [x] 5.2 Implement `along_track_distance`

## 6. Tests & validation

- [x] 6.1 Write tests covering every scenario in `specs/geo-primitives/spec.md`
- [x] 6.2 Add reference-value tests (e.g. JFK–LHR ≈ 3000 nm) asserting within 0.5% tolerance
- [x] 6.3 Add edge-case tests: identical points, antimeridian crossing, poles, meridian and constant-latitude rhumb lines
- [x] 6.4 Run `openspec validate geo-primitives` and confirm the change passes
