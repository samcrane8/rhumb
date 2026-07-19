## 1. Package setup

- [x] 1.1 Create the `rhumb/optimizer/` package with a public `__init__` (dependency-free; interfaces injected)
- [x] 1.2 Define a `CruiseProfile` input (aircraft type, mass, cruise altitude, cruise TAS/Mach)

## 2. Segment evaluation

- [x] 2.1 Implement `SegmentMetrics` (distance, ground speed, time_s, fuel_kg)
- [x] 2.2 Implement segment evaluation: along-track wind at the segment (via `wind-model` `track_components`), ground speed = TAS + along (floored positive), time, fuel via `performance-model`

## 3. Objectives

- [x] 3.1 Define the objective type (`SegmentMetrics -> float`, non-negative)
- [x] 3.2 Implement built-ins: `min_fuel`, `min_time`, `min_cost(cost_index)` (fuel + cost_index * time_min)

## 4. Optimization

- [x] 4.1 Implement Dijkstra shortest-path over `RouteNetwork` using the objective as edge cost
- [x] 4.2 Raise a clear error when no path connects origin and destination

## 5. Result & trajectory

- [x] 5.1 Implement `OptimizedRoute` (ordered fixes, total fuel/time, per-leg breakdown)
- [x] 5.2 Build a `flightplan-model` `Trajectory` with cumulative timestamps from a departure time at cruise altitude

## 6. Tests & validation

- [x] 6.1 Write tests covering every scenario in `specs/route-optimizer/spec.md` (inject `CalmWindField` + a stub `PerformanceModel`)
- [x] 6.2 Add segment-evaluation tests: tailwind vs calm vs headwind, extreme-headwind flooring
- [x] 6.3 Add routing tests: optimal path, lower-cost alternative preferred, wind changes the choice, no-path error
- [x] 6.4 Add result tests: totals equal sum of legs, trajectory timestamps accumulate from departure
- [x] 6.5 Ensure `pytest` passes the 90% coverage gate
- [x] 6.6 Run `openspec validate route-optimizer` and confirm the change passes
