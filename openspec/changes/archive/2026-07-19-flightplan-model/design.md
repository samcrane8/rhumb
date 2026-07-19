## Context

`geo-primitives` established the coordinate/units conventions (WGS-84 `(lat, lon)` degrees,
`Distance` in nautical miles, bearings in degrees true). `flightplan-model` builds the domain
vocabulary directly on those types. It is still pure and data-only — no navdata, winds, or
performance — so it stays cheap to depend on. The design choices here (immutability,
serialization shape, unit conventions for altitude/time) set the contract every later
capability inherits.

## Goals / Non-Goals

**Goals:**
- Small, immutable value types for waypoint, leg, route, 4D trajectory, and flight context.
- Reuse `geo-primitives` for all geometry — no duplicated distance/bearing math.
- Stable, versioned JSON serialization so plans persist and round-trip losslessly.
- Validation that fails fast (e.g. a route needs at least two waypoints).

**Non-Goals:**
- No optimization, winds, performance, or navdata — those are later capabilities that
  *consume* this model.
- No standard interchange formats (ICAO FPL, GeoJSON) — that is `dispatch-release`; this
  change defines only the internal JSON shape.
- No mutable route-editing/builder API in this cut; construct from a full waypoint list.

## Decisions

- **Immutable `@dataclass(frozen=True)` types**, consistent with `Coordinate`/`Distance`.
  Derived quantities (leg distance, route total) are computed on access, keeping a single
  source of truth. *Alternative:* mutable models with cached fields — rejected as premature and
  a staleness risk.
- **`Waypoint` wraps a `Coordinate`** rather than re-storing lat/lon, so validation and
  geometry live in one place. Identifier and altitude are optional (an enroute lat/lon point
  need not be named).
- **`Leg` is derived, not stored geometry.** It holds two waypoints and computes
  `distance`/`initial_bearing` from `geo-primitives` on demand. A `Route` exposes its legs by
  pairing consecutive waypoints.
- **Altitude in feet, time as timezone-aware UTC `datetime`.** Feet and UTC are the aviation
  norms; requiring tz-aware datetimes avoids naive/aware ambiguity in trajectories.
- **Serialization: `to_dict`/`from_dict` with a top-level `schema_version`.** Plain JSON-able
  dicts (no third-party schema dependency) keep the model portable; the version field lets the
  shape evolve without breaking persisted plans. Coordinates serialize as `[lat, lon]`,
  distances are re-derived (not persisted) to avoid a redundant, drift-prone field.

## Risks / Trade-offs

- **Serialization drift as the model grows** → Mitigation: the `schema_version` field plus
  round-trip tests (`from_dict(to_dict(x)) == x`) for every type.
- **Recomputing derived distances on each access has a cost** → Mitigation: negligible at
  routing scale; revisit with memoization only if profiling in `route-optimizer` shows it.
- **Over-fitting the model to great-circle legs** → Mitigation: keep `Leg` geometry-agnostic
  in its public surface so rhumb or airway-constrained legs can be represented later.

## Migration Plan

Greenfield capability — no migration. Ships as a new `rhumb/model/` package with tests.

## Open Questions

- Should `Trajectory` carry per-point fuel/weight now, or wait until `performance-model`
  defines those? Leaning toward keeping `TrajectoryPoint` to lat/lon/alt/time here and letting
  `performance-model` add an enriched trajectory type. To confirm during apply.
