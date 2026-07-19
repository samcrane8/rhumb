# Rhumb Roadmap

*Derived from [`airline-routing-oss-pitch.md`](./airline-routing-oss-pitch.md) · Draft v1 · July 2026*

Each section below is a planned **OpenSpec capability**. The capability name (kebab-case)
maps to `openspec/specs/<capability>/spec.md` once shipped, and to an in-flight change
under `openspec/changes/<name>/` while being built. Kick off any section with:

```bash
/opsx:propose "<capability description>"
```

See [`CLAUDE.md`](../CLAUDE.md) for the spec-driven workflow.

---

## Strategic frame

The pitch's recommended play is **open core**:

1. **Open the engine** — trajectory/route optimizer + performance stack, built on/around
   [OpenAP](https://github.com/junzis/openap). This is the community magnet and moat-eroder.
2. **Monetize the un-fun parts** — licensed navdata integration, certification, support,
   hosted API.
3. **Wedge on the un-incumbented edge** — drones/UTM, eVTOL, sustainability analytics,
   small operators — *not* a frontal assault on Jeppesen's airline accounts.
4. **Expand upmarket later** — analytics/advisory → certified dispatch as trust compounds.

The roadmap sequences capabilities to deliver the **open engine first** (Phases 0–1), make
it **dispatch-useful** (Phase 2), then build the **wedge differentiators** (Phase 3) and
**productization/monetization seams** (Phase 4).

### Capability dependency graph

```
Phase 0  geo-primitives ──┬──> flightplan-model ──┐
                          │                        │
Phase 1  performance-model│   wind-model   route-network
                          └────────┴───────────┴──> route-optimizer
                                                          │
Phase 2                          fuel-planning ──> dispatch-release   weather-hazards
                                                          │
Phase 3                          emissions-analytics      utm-routing
                                                          │
Phase 4    api-service     navdata-integration     cli
```

---

## Phase 0 — Foundations

The primitives every other capability builds on. Small, pure, heavily tested, zero external
data dependencies.

### `geo-primitives`
**Why:** Every routing calculation needs correct spherical/ellipsoidal geometry. The
product is literally named after the rhumb line — this is table stakes.
**Scope (key requirements):**
- Great-circle distance, bearing, and intermediate-point interpolation between waypoints.
- Rhumb-line (constant-bearing) distance and path.
- WGS-84 coordinate handling; nautical-mile / degree / radian conversions.
- Cross-track / along-track distance helpers.
**Depends on:** —
**Propose:** `/opsx:propose "geo-primitives: great-circle and rhumb-line geodesy on WGS-84"`

### `flightplan-model`
**Why:** A shared, versioned data model for waypoints, legs, routes, and 4D trajectories so
every downstream capability speaks the same language.
**Scope:**
- Waypoint, leg, route, and 4D-trajectory (lat/lon/alt/time) types with explicit units.
- Aircraft/flight context (type, payload, cruise level, cost index) as inputs.
- Serialization to/from a stable internal JSON schema.
**Depends on:** `geo-primitives`
**Propose:** `/opsx:propose "flightplan-model: core waypoint/route/4D-trajectory data model"`

---

## Phase 1 — The open engine

The credible open alternative to the incumbents' performance + optimization stack. This is
the community magnet.

### `performance-model`
**Why:** Fuel-optimal routing needs real airframe/engine performance. OpenAP is the
credible open BADA alternative — wrap and extend it.
**Scope:**
- Integrate OpenAP for thrust, drag, fuel flow, and emissions by aircraft type.
- Per-phase performance: climb, cruise, descent (fuel burn, speed/altitude envelopes).
- Clean interface so a licensed model (e.g. BADA) can be swapped in behind the same API.
**Depends on:** `flightplan-model`
**Propose:** `/opsx:propose "performance-model: OpenAP-backed aircraft performance (thrust, drag, fuel, emissions)"`

### `wind-model`
**Why:** Wind is the single biggest lever on a fuel-optimal trajectory.
**Scope:**
- Ingest gridded forecast winds/temps (GRIB2) for a given valid time.
- Interpolate wind and temperature at any lat/lon/altitude along a trajectory.
- ISA standard-atmosphere fallback when no forecast is available.
**Depends on:** `flightplan-model`
**Propose:** `/opsx:propose "wind-model: GRIB2 winds-aloft ingestion and interpolation"`

### `route-network`
**Why:** Real routes traverse an airway/waypoint graph or free-route airspace, not raw
great-circles. Navdata is the incumbents' moat, so the ingestion boundary must be pluggable.
**Scope:**
- Airway/waypoint graph model with a pluggable navdata source.
- Open-data adapter (OpenAIP / public AIPs) as the default, licensed adapters behind the
  same interface.
- Free-route-airspace support (direct routing within a region).
- AIRAC-cycle awareness (data validity windows).
**Depends on:** `flightplan-model`
**Propose:** `/opsx:propose "route-network: pluggable airway/free-route navigation graph"`

### `route-optimizer`
**Why:** The core deliverable — the wind/fuel/cost-optimal 4D trajectory. The thing an
operator actually wants.
**Scope:**
- Lateral optimization over the route network given winds and performance.
- Vertical profile / step-climb optimization and cost-index trade of time vs. fuel.
- Gate-to-gate 4D trajectory output with per-leg fuel and time.
- Pluggable objective (min-fuel, min-cost, min-time).
- **Pluggable search strategy — plug and play.** The optimization algorithm sits behind a
  single interface so it can be swapped without touching callers or the segment/objective
  model: Dijkstra ships first (correct for non-negative costs, no extra deps); **A\*** (with an
  admissible great-circle/best-case-fuel heuristic), bidirectional search, or a MILP/OR-solver
  backend for vertical/step-climb can drop in later. The segment-evaluation kernel and the
  search are kept separate precisely so this stays a swap, not a rewrite — and so a
  vectorized/native core can replace the hot path behind the same interface.
**Depends on:** `performance-model`, `wind-model`, `route-network`
**Propose:** `/opsx:propose "route-optimizer: wind/fuel/cost-optimal 4D trajectory"`

---

## Phase 2 — Dispatch-grade planning

Turns an optimal trajectory into something an operator can plan a real flight around
(uncertified, but structured and correct).

### `fuel-planning`
**Why:** A trajectory isn't a flight plan without a defensible fuel policy.
**Scope:**
- Fuel breakdown: taxi, trip, contingency, alternate, final reserve, extra.
- Payload/range and takeoff-weight feasibility checks.
- Configurable fuel-policy rules (operator- and regulator-flavored).
**Depends on:** `route-optimizer`
**Propose:** `/opsx:propose "fuel-planning: trip/reserve/alternate fuel policy and payload-range"`

### `dispatch-release`
**Why:** Package the plan into standard, shareable artifacts.
**Scope:**
- ICAO flight-plan (FPL) format output.
- Human-readable operational flight plan / dispatch summary.
- Alternate-airport selection inputs and outputs.
**Depends on:** `fuel-planning`
**Propose:** `/opsx:propose "dispatch-release: ICAO FPL and operational flight plan output"`

### `weather-hazards`
**Why:** Optimal routing must respect hazardous weather.
**Scope:**
- Ingest SIGMET / convective / turbulence / icing regions.
- Lateral and vertical avoidance constraints fed to `route-optimizer`.
- ETOPS / diversion-adequacy considerations (later refinement).
**Depends on:** `route-optimizer`, `wind-model`
**Propose:** `/opsx:propose "weather-hazards: SIGMET/turbulence/icing avoidance constraints"`

---

## Phase 3 — Wedge differentiators

Where Rhumb wins the un-incumbented edge.

### `emissions-analytics`
**Why:** Sustainability analytics is a wedge segment with real willingness-to-pay and no
entrenched open tool.
**Scope:**
- CO₂ / NOx accounting per trajectory (via `performance-model`).
- Contrail-aware routing option (avoid ice-supersaturated regions).
- Fuel-burn / emissions reporting and scenario comparison.
**Depends on:** `route-optimizer`, `performance-model`
**Propose:** `/opsx:propose "emissions-analytics: CO2/contrail-aware routing and reporting"`

### `utm-routing`
**Why:** Drones/UTM and eVTOL have *no* entrenched incumbent and want open, API-first tooling.
**Scope:**
- Low-altitude routing profiles (corridors, geofences, no-fly zones).
- eVTOL/drone performance profiles via the `performance-model` interface.
- Airspace-authorization / corridor constraints.
**Depends on:** `route-optimizer`, `route-network`
**Propose:** `/opsx:propose "utm-routing: low-altitude drone/eVTOL routing profiles"`

---

## Phase 4 — Productization & monetization seams

The "un-fun parts" the pitch says to monetize, plus the interfaces that make the engine
consumable.

### `api-service`
**Why:** A hosted/managed API is the primary commercial surface.
**Scope:**
- REST (and/or gRPC) endpoints for planning, optimization, and analytics.
- Request/response schemas, versioning, authentication, rate limiting.
**Depends on:** `route-optimizer` (+ Phase 2/3 capabilities as exposed)
**Propose:** `/opsx:propose "api-service: hosted planning/optimization API"`

### `navdata-integration`
**Why:** Licensed navdata integration is the core monetization seam — the expensive part
customers will pay to have handled.
**Scope:**
- Licensed navdata adapters (e.g. Jeppesen/Lido) behind the `route-network` interface.
- AIRAC-cycle management and update pipeline.
- Entitlement/licensing enforcement boundary.
**Depends on:** `route-network`
**Propose:** `/opsx:propose "navdata-integration: licensed navdata adapters and AIRAC management"`

### `cli`
**Why:** A first-class CLI drives adoption and scripting for the open engine.
**Scope:**
- Commands to plan a route, optimize, and export a flight plan.
- Config for aircraft, navdata source, and objective.
**Depends on:** `route-optimizer`, `dispatch-release`
**Propose:** `/opsx:propose "cli: command-line interface for planning and export"`

---

## Out of scope (for now)

Per the pitch, these are adjacent expansions to revisit once the Layer-1 engine has traction:

- **Layer 2 — Network & schedule planning** (which city pairs / frequencies / fleet).
- **Layer 3 — Crew & tail-assignment optimization** (pairing, rostering, aircraft routing).
- **Certified dispatch** — the liability/certification path, pursued only after data
  coverage and trust compound.

---

## Suggested build order

1. `geo-primitives` → `flightplan-model`  *(Phase 0 — foundations)*
2. `performance-model`, `wind-model`, `route-network`  *(Phase 1 — parallelizable)*
3. `route-optimizer`  *(Phase 1 — integrates the above)*
4. `fuel-planning` → `dispatch-release`; `weather-hazards`  *(Phase 2)*
5. `emissions-analytics`; `utm-routing`  *(Phase 3 — wedge)*
6. `api-service`, `navdata-integration`, `cli`  *(Phase 4 — productize)*

Start the first feature: `/opsx:propose "geo-primitives: great-circle and rhumb-line geodesy on WGS-84"`
