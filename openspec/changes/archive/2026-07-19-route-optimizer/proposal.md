## Why

This is the core deliverable — the thing an operator actually wants: the wind/fuel/cost-optimal
route through the network. Every prior Phase-1 capability exists to feed it: `route-network`
supplies the graph, `wind-model` the winds that set ground speed, `performance-model` the fuel
burn. This change ties them together into an optimizer that scores candidate routes and returns
the best one as a 4D trajectory. It is also, per the tech-stack analysis, where Python's
performance ceiling gets real — so the hot path is kept isolable for a future native core.

## What Changes

- Introduce a `route-optimizer` capability: minimum-cost lateral routing over the network under
  wind and performance, with a pluggable objective and 4D-trajectory output.
- Segment evaluation — for a network segment flown at a cruise state, compute ground speed
  (true airspeed adjusted by the along-track wind), elapsed time, and fuel burned (fuel flow ×
  time), using `wind-model` and `performance-model` through their interfaces.
- Objective — a pluggable cost function over segment metrics, with built-ins for **minimum
  fuel**, **minimum time**, and **minimum cost** (fuel plus a cost-index weighting of time).
- Lateral optimization — find the minimum-objective-cost path from an origin fix to a
  destination fix through the `RouteNetwork`; raise a clear error when no path exists.
- Result & 4D trajectory — return the ordered fixes, total fuel and time, per-leg breakdown, and
  a `flightplan-model` `Trajectory` with cumulative times from a departure time at the cruise
  level.

## Capabilities

### New Capabilities
- `route-optimizer`: Minimum-cost lateral routing over the navigation network under wind and
  aircraft performance — segment evaluation, pluggable fuel/time/cost objectives, shortest-path
  optimization, and gate-to-gate 4D-trajectory output.

### Modified Capabilities
<!-- None. Consumes route-network, wind-model, performance-model, flightplan-model, geo. -->

## Impact

- **New code:** a `rhumb/optimizer/` package (segment evaluation, objectives, path search, result).
- **Depends on:** `route-network` (graph), `wind-model` (`WindField`), `performance-model`
  (`PerformanceModel`), `flightplan-model` (`Trajectory`), `geo-primitives` (bearings/distance).
- **Dependencies:** none — lateral optimization uses a pure-Python shortest-path search. The
  optimizer depends on the *interfaces* of wind/performance, so a caller injects any backend
  (e.g. `CalmWindField` + any `PerformanceModel`); no heavy solver or optional extra is required.
- **Downstream:** its 4D trajectory feeds `fuel-planning`, `dispatch-release`, and
  `emissions-analytics`.
- **Units:** fuel in kg, time in seconds, distance in nautical miles, speed in knots — consistent
  with the upstream capabilities.
