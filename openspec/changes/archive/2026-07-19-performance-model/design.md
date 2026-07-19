## Context

This is Rhumb's first capability with a heavy external dependency and the first with a
"pluggable backend" requirement flagged back in the roadmap. OpenAP (`junzis/openap`, LGPL-3.0)
provides `FuelFlow`, `Thrust`, `Drag`, and `Emission` classes keyed by ICAO aircraft type. It
pulls numpy/scipy/pandas, which we do not want in the core install. The moat the pitch
identifies is *data + liability*, not the algorithm, so the licensed-model swap (BADA) must be
a first-class design concern even though we only ship the OpenAP backend now.

## Goals / Non-Goals

**Goals:**
- A small, stable `PerformanceModel` interface that `route-optimizer` can depend on without
  knowing which backend computes the numbers.
- An OpenAP-backed implementation of that interface.
- Fuel flow / thrust / drag at a point, per-phase (climb/cruise/descent) fuel-and-time
  estimates, and CO₂ emissions.
- OpenAP kept as an optional install extra.

**Non-Goals:**
- No trajectory *optimization* — that is `route-optimizer`; this capability only answers
  "what does this aircraft burn in this state?".
- No winds/atmosphere modelling beyond what performance needs (ISA); winds are `wind-model`.
- No BADA adapter in this change — only the interface seam that makes it addable later.
- No certification-grade accuracy claims; OpenAP is a research model.

## Decisions

- **Abstract `PerformanceModel` base (Protocol/ABC) with concrete `OpenApPerformanceModel`.**
  Callers depend on the abstraction. *Alternative:* call OpenAP directly — rejected; it welds
  the optimizer to one research library and blocks the licensed-model business model.
- **A `PerformanceState` value object** (mass_kg, altitude_ft, and speed as Mach *or* TAS)
  as the single input to point queries, so the interface signature stays stable as inputs grow.
- **OpenAP is an optional dependency** exposed as the `performance` extra. The adapter imports
  OpenAP lazily inside `__init__` and raises a clear, actionable error
  ("install rhumb[performance]") if it is missing — importing `rhumb.performance` must never
  hard-fail for core users.
- **Emissions via emission indices.** CO₂ is `fuel_kg * EI_CO2` (≈3.16 kg CO₂/kg fuel, a fixed
  physical constant), computed in Rhumb so basic CO₂ works even without OpenAP's `Emission`
  model; NOx/H₂O delegate to OpenAP when available. *Alternative:* rely entirely on OpenAP —
  rejected so the headline CO₂ number has no optional-dependency requirement.
- **SI-first units** (kg, kg/s, newtons) with feet/knots at the boundary to match
  `flightplan-model`. Conversions live in one place.

## Risks / Trade-offs

- **OpenAP coverage is limited to modelled aircraft types** → Mitigation: expose
  `supported_aircraft()` and raise a clear error on unknown types; document the limitation.
- **Heavy transitive deps (numpy/scipy/pandas)** → Mitigation: optional extra; core stays
  dependency-free; CI installs the extra only for the performance test job.
- **LGPL-3.0 of OpenAP vs. Rhumb's Apache-2.0** → Mitigation: OpenAP is an optional,
  independently-installed dependency imported at runtime (not vendored), keeping it at arm's
  length; note this in packaging. Flag for a licensing review before release.
- **Test determinism without OpenAP installed** → Mitigation: interface-level and CO₂ tests
  run everywhere; OpenAP-backed tests are marked and skipped when OpenAP is absent, so the
  coverage gate does not depend on the optional extra.

## Migration Plan

Greenfield capability. Ships `rhumb/performance/` plus the `performance` optional extra and a
CI job that installs it. No migration.

## Open Questions

- Speed input: standardize on Mach for cruise and CAS/TAS for climb/descent, or accept both and
  normalize internally? Leaning toward a `PerformanceState` that accepts either and normalizes.
  To confirm during apply.
- Should per-phase estimates integrate over the segment (stepwise) or use a single
  representative state? Leaning stepwise with a coarse default step, refinable later.
