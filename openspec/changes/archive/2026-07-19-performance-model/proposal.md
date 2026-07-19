## Why

Fuel-optimal routing needs real airframe/engine performance — how much fuel an aircraft burns
at a given weight, altitude, and speed. This is the number every later capability
(`route-optimizer`, `fuel-planning`, `emissions-analytics`) multiplies against. OpenAP is the
credible open alternative to EUROCONTROL's licensed BADA model and anchors Rhumb's
"open the engine" strategy, so we wrap it behind a stable interface now — and keep that
interface backend-agnostic so a licensed model can be swapped in later without touching callers.

## What Changes

- Introduce a `performance-model` capability: a backend-agnostic interface for aircraft
  performance plus an OpenAP-backed implementation.
- `PerformanceModel` interface — given an aircraft type and a performance state (mass,
  altitude, speed), returns fuel flow, thrust, and drag.
- Per-phase estimates — fuel burned and time for a climb, cruise, or descent segment.
- Emissions — CO₂ (and, where available, NOx/H₂O) derived from fuel burn.
- Aircraft-type support — a queryable list of supported types; unknown types raise a clear error.
- OpenAP adapter — `OpenApPerformanceModel` implementing the interface, with OpenAP as an
  **optional** dependency so `geo-primitives`/`flightplan-model` users aren't forced to install it.

## Capabilities

### New Capabilities
- `performance-model`: Backend-agnostic aircraft performance (fuel flow, thrust, drag,
  per-phase estimates, emissions) with an OpenAP-backed implementation and a pluggable
  interface for licensed models.

### Modified Capabilities
<!-- None. Consumes flightplan-model types; does not change their requirements. -->

## Impact

- **New code:** a `rhumb/performance/` package (interface + OpenAP adapter + emissions).
- **Depends on:** `flightplan-model` (trajectory/flight-context types), `geo-primitives` (units).
- **New dependency:** [OpenAP](https://github.com/junzis/openap) as an **optional** extra
  (`pip install rhumb[performance]`); it pulls numpy/scipy/pandas, so it stays out of the core.
- **Downstream:** provides the fuel/thrust/drag/emissions numbers `route-optimizer`,
  `fuel-planning`, and `emissions-analytics` consume.
- **Units:** fuel flow in kg/s, fuel mass in kg, thrust/drag in newtons, consistent with SI;
  altitude in feet and speed as Mach or knots true airspeed, matching `flightplan-model`.
