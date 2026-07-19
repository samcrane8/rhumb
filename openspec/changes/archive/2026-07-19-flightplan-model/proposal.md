## Why

`geo-primitives` gives Rhumb correct geometry but no vocabulary for a *flight*. Every Phase 1+
capability (`performance-model`, `wind-model`, `route-network`, `route-optimizer`) needs to
consume and produce the same route and trajectory objects. Defining that shared, versioned
data model now — before the optimizer exists — prevents each capability from inventing its own
incompatible types.

## What Changes

- Introduce a `flightplan-model` capability: the core in-memory data model every routing
  capability speaks.
- `Waypoint` — a named position (built on `geo-primitives` `Coordinate`) with an optional
  identifier and optional altitude.
- `Leg` — a directed segment between two waypoints, exposing great-circle distance and
  initial bearing via `geo-primitives`.
- `Route` — an ordered sequence of waypoints (two or more), with total distance and iteration
  over its legs.
- `TrajectoryPoint` and `Trajectory` — a time- and altitude-stamped 4D path (lat/lon/alt/time)
  that optimization and analytics produce and consume.
- `FlightContext` — the planning inputs for a route: aircraft type, payload, planned cruise
  level, and cost index.
- Stable JSON serialization (`to_dict`/`from_dict`) for every type, with an explicit
  `schema_version`, so plans round-trip and persist across sessions.

## Capabilities

### New Capabilities
- `flightplan-model`: Core waypoint / leg / route / 4D-trajectory data model plus flight
  context and stable JSON serialization — the shared vocabulary for all routing capabilities.

### Modified Capabilities
<!-- None. Consumes geo-primitives but does not change its requirements. -->

## Impact

- **New code:** a `rhumb/model/` package.
- **Depends on:** `geo-primitives` (`Coordinate`, `Distance`, great-circle functions).
- **Dependencies:** none beyond the standard library; JSON only (no third-party schema lib).
- **Downstream:** establishes the route/trajectory/context contract consumed by
  `performance-model`, `wind-model`, `route-network`, and `route-optimizer`.
- **Units:** reuses the `geo-primitives` unit conventions (nautical miles, degrees true);
  altitude in feet, time as timezone-aware UTC timestamps.
