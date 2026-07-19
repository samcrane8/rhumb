## Context

The capstone of Phase 1: it composes `route-network`, `wind-model`, and `performance-model`
through their interfaces. The tech-stack analysis flags this as (a) the core deliverable with
real academic pull, (b) where Python's performance ceiling bites (graph search over a large
airway network, per-leg performance/wind evaluation), and (c) the place to settle the solver
substrate. It also names the watch-point: keep the hot numeric paths isolable so a future
NumPy/Numba/Rust core can drop in without reshaping callers.

## Goals / Non-Goals

**Goals:**
- Minimum-cost lateral routing from origin to destination over the `RouteNetwork`.
- Segment metrics (ground speed, time, fuel) from wind + performance via their interfaces.
- A pluggable objective with min-fuel / min-time / min-cost built-ins.
- A gate-to-gate 4D `Trajectory` plus a per-leg breakdown and totals.
- Dependency-free: no heavy solver; backends are injected as interfaces.

**Non-Goals:**
- **No vertical/step-climb optimization in this cut** — a single cruise altitude. Vertical profile
  optimization (and the MILP/continuous-solver substrate it needs) is a follow-on change.
- No mass integration along the route — a representative constant cruise mass this cut (fuel
  burn reduces weight in reality; deferred to keep the first cut tractable and honest).
- No SIDs/STARs/procedures, no time-varying winds along the flight, no reserves/alternates
  (that is `fuel-planning`).

## Decisions

- **Lateral optimization = pure-Python Dijkstra over the network.** Non-negative segment costs
  (fuel, time, and cost-index-weighted combinations are all ≥ 0) make Dijkstra correct and
  sufficient; no MILP/OR-Tools dependency is justified yet. *Alternatives:* A* (needs an
  admissible heuristic — a great-circle/min-fuel lower bound; a clean later optimization),
  OR-Tools/MILP (deferred until vertical optimization genuinely needs it). This settles the
  tech-stack "solver substrate" question for the first cut: **custom Dijkstra now, revisit for
  vertical.**
- **Depend on interfaces, not backends.** The optimizer takes a `RouteNetwork`, a `WindField`,
  and a `PerformanceModel` (plus a cruise spec: aircraft type, mass, altitude, speed). This keeps
  it dependency-free and trivially testable with `CalmWindField` + a stub performance model, and
  means the openap/cfgrib extras never leak into the optimizer.
- **Segment metrics.** For a segment of great-circle distance `d` at cruise true airspeed `TAS`:
  the along-track wind component (from `wind-model`'s `track_components`, sampled at the segment
  midpoint on the initial bearing) gives ground speed `GS = TAS + along`; `time = d / GS`;
  `fuel = fuel_flow(state) × time` from `performance-model`. Ground speed is floored at a small
  positive value so an extreme modelled headwind cannot produce a non-positive or infinite time.
- **Objective is a callable** `SegmentMetrics -> float` returning a non-negative cost; built-ins
  `min_fuel`, `min_time`, `min_cost(cost_index)` where cost = `fuel_kg + cost_index × time_min`.
  Pluggable so `emissions-analytics` can later inject a CO₂/contrail-weighted objective.
- **Isolable hot path.** Segment evaluation and the Dijkstra relaxation are separated so the
  per-edge numeric kernel can be vectorized/native later behind the same call. Flagged per the
  language watch-point.

## Risks / Trade-offs

- **Python performance on large networks** → Mitigation: Dijkstra with a binary heap is adequate
  for regional graphs now; the segment kernel and search are isolated so a vectorized/native
  backend can replace them without changing callers. Explicitly the deferred-native-core seam.
- **Constant-mass / single-altitude simplification reduces accuracy** → Mitigation: documented as
  a first cut; the result/trajectory shape already carries per-leg metrics so mass-integration and
  vertical steps can be added without changing the output contract.
- **Extreme modelled winds** → Mitigation: floor ground speed at a small positive value and cover
  the strong-headwind case with a test.

## Migration Plan

Greenfield capability. Ships `rhumb/optimizer/`. No migration. Vertical optimization and
mass-integration are follow-on changes that extend, not replace, this contract.

## Open Questions

- Heuristic for A*: adopt a great-circle/best-case-fuel admissible heuristic once profiling shows
  Dijkstra is the bottleneck? Leaning yes, as a later optimization behind the same result.
- Where to sample wind on a segment: midpoint (this cut) vs. integrate along the segment? Midpoint
  now; stepwise integration when accuracy demands.
- Cruise-speed source: take an explicit cruise speed vs. derive an economy speed from
  `performance-model`? Explicit this cut; a speed-optimizing layer can come with vertical/step work.
