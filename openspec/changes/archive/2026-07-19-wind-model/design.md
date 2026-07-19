## Context

This is the stack's first *met-data* capability and its second heavy-dependency boundary (after
OpenAP). The tech-stack analysis flags the GRIB library as a real decision: `cfgrib`+`xarray`
(ecosystem-standard, pulls the eccodes C library) vs. `pygrib` vs. a minimal custom parser — and
warns that eccodes install friction is exactly the community-magnet-eroding kind of pain. It also
stresses that wind is the biggest fuel lever, so interpolation accuracy is a
credibility-by-accuracy concern. The design goal is therefore to keep the *numerics* pure,
reference-validated, and dependency-free, and to isolate only the GRIB *file parsing* behind an
optional extra.

## Goals / Non-Goals

**Goals:**
- A stable `WindField` interface `route-optimizer` can depend on without knowing the data source.
- Reference-validated ISA atmosphere and a dependency-free calm-wind fallback.
- Pure-Python gridded trilinear interpolation so the core numerics are always tested.
- Track-relative (head/tail/cross) decomposition — the form the optimizer actually consumes.
- GRIB2 ingestion available but confined to an optional `wind` extra.

**Non-Goals:**
- No optimization or route scoring — that is `route-optimizer`; this only answers "what is the
  wind/temperature here?".
- No weather *hazards* (SIGMET/turbulence/icing) — that is `weather-hazards`, which reuses this
  ingestion muscle.
- No time interpolation across forecast steps in this cut; a field represents one valid time.
- No numpy-backed performance optimization yet; correctness first, with the interface kept so a
  vectorized backend can replace the pure-Python grid later.

## Decisions

- **Split numerics from ingestion.** The interface, ISA, `CalmWindField`, `GriddedWindField`
  (trilinear interpolation), and track-relative components are **pure Python, zero-dependency,
  always tested**. Only the GRIB2 *loader* needs the extra. This directly serves
  credibility-by-accuracy (the fuel-lever numerics are auditable and reference-validated) and the
  dependency-discipline policy. *Alternative:* numpy-backed grid in the core — rejected to keep
  the core dependency-free; revisit behind the same interface if profiling in `route-optimizer`
  demands it.
- **GRIB library: `cfgrib` + `xarray`, as the optional `wind` extra.** Ecosystem-standard, best
  interop with the met world, and it produces labelled arrays that map cleanly onto
  `GriddedWindField`. The known cost is the eccodes C dependency; we accept it *only* in the
  extra, document the install, and keep the loader thin so `pygrib` or a lighter parser could
  replace it behind the same `load_grib2()` function. *Alternatives:* `pygrib` (same eccodes
  cost, smaller ecosystem), minimal custom GRIB2 parser (no C dep but a large correctness/mainten-
  ance burden on a fuel-critical path) — both deferred.
- **Units & convention:** wind as `u` (eastward) / `v` (northward) components in **knots**,
  temperature in **Celsius**, altitude in **feet** — met u/v convention on the boundary, aviation
  units matching `flightplan-model`. Head/tail is the wind component *along* the aircraft track
  (negative = headwind), cross-wind the perpendicular component.
- **Out-of-bounds sampling clamps to the grid edge** (documented) rather than raising, so a
  trajectory grazing the grid boundary still yields a usable value; `route-optimizer` should not
  crash on an edge point. Altitude below/above the grid clamps to the nearest level.
- **ISA model:** troposphere with the standard 1.98 °C/1000 ft lapse from 15 °C at MSL up to the
  tropopause (~36 089 ft, −56.5 °C), isothermal above. Validated against published ISA values.

## Risks / Trade-offs

- **eccodes install friction erodes the community magnet** → Mitigation: GRIB confined to the
  optional extra; core users never touch it; document the install; loader thin enough to swap.
- **Pure-Python interpolation over a global grid is memory/CPU-heavy** → Mitigation: correctness
  first; the `WindField` interface lets a numpy/vectorized `GriddedWindField` drop in later
  without changing callers (same isolable-hot-path discipline flagged for `route-optimizer`).
- **Coverage of the GRIB loader without the extra** → Mitigation: mirror `performance-model` —
  the loader is validated by `wind`-gated tests and omitted from the coverage floor, so the gate
  passes in the dependency-free core environment.
- **u/v sign/convention mistakes are silent and fuel-costly** → Mitigation: explicit head/tail
  sign convention, and tests asserting a pure tailwind increases and a pure headwind decreases the
  along-track component.

## Migration Plan

Greenfield capability. Ships `rhumb/wind/` plus the `wind` optional extra and a CI job that
installs it. No migration.

## Open Questions

- Vertical coordinate: interpolate on pressure levels (native GRIB) or pre-convert to
  geometric/pressure altitude in feet? Leaning on storing levels as altitude-in-feet in
  `GriddedWindField` and having the loader convert, keeping the interface aviation-native. Confirm
  during apply.
- Should `CalmWindField` also be the automatic fallback a `GriddedWindField` delegates to outside
  its bounds, rather than clamping? Leaning clamp-within-grid now, revisit when `route-optimizer`
  exercises real grids.
