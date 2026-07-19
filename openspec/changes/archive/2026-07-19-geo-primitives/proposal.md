## Why

Every routing calculation in Rhumb — distances, bearings, path interpolation, cross-track
error — depends on correct spherical and ellipsoidal geometry. There is nothing to build on
yet, and the product is named after the rhumb line, so a small, pure, heavily-tested geodesy
core is the natural first capability that every later phase (`flightplan-model`,
`route-optimizer`, and beyond) will consume.

## What Changes

- Introduce a `geo-primitives` capability providing pure geodesy functions with no external
  data dependencies.
- Great-circle distance, initial/final bearing, and intermediate-point interpolation between
  two coordinates.
- Rhumb-line (constant-bearing) distance and path between two coordinates.
- Cross-track and along-track distance of a point relative to a great-circle path.
- Destination-point given a start, bearing, and distance.
- WGS-84 coordinate representation with validation and explicit unit handling
  (nautical miles, kilometers, degrees, radians).

## Capabilities

### New Capabilities
- `geo-primitives`: Pure great-circle and rhumb-line geodesy on WGS-84 — distance, bearing,
  interpolation, cross-track/along-track, and destination-point calculations with explicit units.

### Modified Capabilities
<!-- None — this is the foundational capability. -->

## Impact

- **New code:** a `geo-primitives` module/package (language/layout decided in `design.md`).
- **Dependencies:** none required beyond the standard math library; the WGS-84 ellipsoid
  constants are defined in-module.
- **Downstream:** establishes the coordinate and units contract that `flightplan-model` and
  all Phase 1+ capabilities will build on.
- **Testing:** validated against published reference values (e.g. known great-circle and
  rhumb-line distances) to fixed tolerances.
