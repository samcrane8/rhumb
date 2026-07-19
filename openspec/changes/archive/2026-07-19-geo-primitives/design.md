## Context

Rhumb has no code yet. This capability is the geodesy foundation every later phase consumes,
so the choices made here (language, coordinate convention, units, error handling) set
conventions for the whole engine. The pitch already anchors Rhumb in the Python aviation
ecosystem — the `rhumb` PyPI namespace and OpenAP (the Phase 1 `performance-model` dependency)
are both Python — so the stack decision is effectively made.

## Goals / Non-Goals

**Goals:**
- Pure, dependency-light geodesy: great-circle and rhumb-line distance, bearing,
  interpolation, cross-track/along-track, and destination-point.
- Explicit, unambiguous units and coordinate order — no silent degree/radian or lat/lon mix-ups.
- Accuracy validated against published reference values to a stated tolerance.
- An API surface that `flightplan-model` and `route-optimizer` can build on unchanged.

**Non-Goals:**
- No navdata, airways, winds, or performance — those are later capabilities.
- No projection/mapping or full ellipsoidal geodesic (Vincenty/Karney) in this change; the
  spherical model is sufficient for routing distances and keeps the first cut simple. The
  ellipsoid can be added behind the same API later if accuracy demands it.
- No I/O or serialization (that is `flightplan-model`).

## Decisions

- **Language: Python 3.11+.** Matches the PyPI namespace and the OpenAP-based Phase 1
  dependencies; lowest-friction for the research/academic community the pitch targets.
  *Alternative considered:* Rust core with Python bindings — better performance but premature
  before the optimizer exists and a barrier to community contribution. Revisit if profiling
  demands it.
- **Spherical earth model with WGS-84 mean radius (6 371 008.8 m).** Simple, fast, and
  accurate to well within routing needs. *Alternative:* ellipsoidal geodesics — deferred (see
  Non-Goals). Radius constant lives in-module so an ellipsoidal backend can replace it.
- **Coordinate convention: `(latitude, longitude)` in decimal degrees**, latitude ∈ [−90, 90],
  longitude ∈ [−180, 180], validated at construction. A single `Coordinate` type carries the
  convention so call sites can't transpose lat/lon.
- **Units are explicit in return types/names.** Distances default to **nautical miles** (the
  aviation unit) with kilometer/meter accessors; bearings are **degrees true** in [0, 360).
- **Pure functions, no global state.** Every function is deterministic and side-effect-free,
  making the spec scenarios directly testable.

## Risks / Trade-offs

- **Spherical vs. ellipsoidal error** → Mitigation: document the ~0.3–0.5% worst-case
  distance error; keep the radius/ellipsoid choice behind the module boundary so an
  ellipsoidal backend can be swapped in without changing callers.
- **Rhumb line degenerates near the poles and along meridians** → Mitigation: handle the
  east–west (constant-latitude) and meridian special cases explicitly and cover them with
  scenarios.
- **Antimeridian (±180°) crossing** → Mitigation: normalize longitude differences to
  [−180, 180] and test great-circle and rhumb paths that cross the antimeridian.

## Migration Plan

Greenfield — no migration. Ships as a new package with its test suite.

## Open Questions

- Package/import name: `rhumb.geo` submodule vs. a standalone `rhumb-geo` distribution.
  Leaning toward a `rhumb.geo` submodule of the main package. To confirm during apply.
