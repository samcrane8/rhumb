## Why

Wind is the single biggest lever on a fuel-optimal trajectory — a headwind or tailwind changes
ground speed, time, and fuel directly. `route-optimizer` cannot make a meaningful decision
without knowing the wind (and temperature, which drives true airspeed and performance) at each
point along a candidate route. This capability provides that, behind an interface so the open
default and any richer data source share one API — and it keeps the heavy GRIB/met dependency
out of the core, matching the dependency-discipline the stack analysis calls for.

## What Changes

- Introduce a `wind-model` capability: a backend-agnostic wind/temperature field plus the
  numerics to sample it, with GRIB2 ingestion isolated to an optional extra.
- `WindField` interface — given a position and altitude, returns the wind (u/v components) and
  temperature at that point.
- `WindSample` type — eastward/northward wind components in knots and temperature in Celsius.
- ISA standard atmosphere — temperature as a function of altitude, reference-validated.
- `CalmWindField` — a zero-wind field returning ISA temperature, the dependency-free fallback
  used when no forecast is available.
- `GriddedWindField` — a wind field backed by a gridded forecast that trilinearly interpolates
  wind and temperature at an arbitrary lat/lon/altitude (pure-Python numerics, no heavy deps).
- Track-relative components — decompose a wind sample into head/tail and cross-wind components
  for a given aircraft track, the form `route-optimizer` consumes.
- Optional GRIB2 ingestion — load a GRIB2 forecast into a `GriddedWindField` via the optional
  `wind` extra; importing the package never requires the extra.

## Capabilities

### New Capabilities
- `wind-model`: Backend-agnostic wind/temperature field — ISA atmosphere, a calm-wind fallback,
  gridded trilinear interpolation, track-relative wind components, and optional GRIB2 ingestion
  behind a `rhumb[wind]` extra.

### Modified Capabilities
<!-- None. Consumes geo-primitives/flightplan-model; does not change their requirements. -->

## Impact

- **New code:** a `rhumb/wind/` package (interface, ISA, calm + gridded fields, GRIB2 loader).
- **Depends on:** `geo-primitives` (positions/bearings, units), `flightplan-model`
  (trajectory sampling).
- **New dependency:** GRIB tooling (`cfgrib`/`xarray`, which pull the eccodes C library) as an
  **optional** `wind` extra (`pip install rhumb[wind]`); the core stays dependency-free.
- **Downstream:** provides the wind/temperature numbers `route-optimizer` uses to score routes,
  and the atmosphere `performance-model` needs for true-airspeed/temperature effects.
- **Units:** wind as u (eastward) / v (northward) components in knots, temperature in Celsius,
  altitude in feet — consistent with `flightplan-model`.
