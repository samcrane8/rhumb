## Context

The first Phase-2 capability. `route-optimizer` produces trip fuel/time; a real dispatch needs the
full fuel policy stacked on top (taxi, contingency, alternate, final reserve, extra) and a
weight-feasibility check. The tech-stack analysis marks this as *pure computation on optimizer
output, no new heavy tech* and *correctness-critical (reference against worked fuel-planning
examples)*. Rhumb is uncertified, so this models standard ICAO/EASA-style policy as a sensible,
configurable default — not a certified fuel calculation.

## Goals / Non-Goals

**Goals:**
- A configurable `FuelPolicy` capturing the standard rules (taxi, contingency, final reserve, extra).
- A `FuelPlan` breakdown whose block total is exactly the sum of its parts.
- Takeoff-weight and maximum-payload feasibility against the aircraft's limits.
- Pure, dependency-free, reference-validated arithmetic.

**Non-Goals:**
- No route or diversion *optimization* — the caller runs `route-optimizer` for the main route and
  for the diversion to the alternate, and passes the resulting fuel figures in.
- No holding-fuel-flow computation — the caller supplies it (from `performance-model` at holding
  conditions); this keeps `fuel-planning` decoupled and pure.
- No certification, no regulator-specific rule packs beyond configurable parameters, no
  multi-alternate / ETOPS / decision-point procedures in this cut.

## Decisions

- **Decouple at the numbers, not the types.** `plan_fuel` takes scalars — trip fuel (kg), trip time
  (s), alternate fuel (kg), holding fuel flow (kg/s) — plus a `FuelPolicy`, rather than an
  `OptimizedRoute`. This keeps the capability pure and independently testable, and lets the same
  function serve any source of a fuel figure. *Alternative:* consume `OptimizedRoute` directly —
  rejected as unnecessary coupling; a thin caller-side adapter can bridge them.
- **Contingency = max(fraction of trip, time-based minimum).** The standard rule is the greater of a
  percentage of trip fuel (default 5%) and a minimum holding time (configurable, default off). Both
  parameters live on `FuelPolicy`; the time-based floor uses the supplied holding fuel flow.
- **Final reserve = holding fuel flow × reserve minutes** (default 30 minutes, jet). Time-based, as
  regulation defines it, with the flow supplied by the caller.
- **Block vs. takeoff vs. minimum block.** `block = taxi + trip + contingency + alternate +
  final_reserve + extra`; `takeoff = block − taxi` (taxi fuel is burned before takeoff);
  `minimum_block = block − extra` (extra is discretionary). Exposed as derived properties so the
  breakdown stays the single source of truth.
- **Weight feasibility is separate and explicit.** `takeoff_weight = OEW + payload + takeoff_fuel`;
  feasible iff `≤ MTOW`; `max_payload = MTOW − OEW − takeoff_fuel`. Kept distinct from the fuel
  breakdown so either can be used alone.
- **Validate inputs.** Negative fuels/weights, a contingency fraction outside [0, 1], or
  non-positive holding flow when a time-based rule needs it are rejected — silent bad fuel figures
  are a safety issue.

## Risks / Trade-offs

- **Uncertified figures used operationally** → Mitigation: model standard policy, document
  "not certified", validate against published worked examples; the configurability keeps it honest
  about which rule set is applied.
- **Holding-flow coupling** → Mitigation: supplied by the caller as a scalar, so `fuel-planning`
  stays pure and the performance source is explicit rather than hidden.
- **Rule drift across regulators** → Mitigation: parameters (fraction, minutes, taxi, extra) are all
  on `FuelPolicy`; regulator-specific presets can be added later without changing the computation.

## Migration Plan

Greenfield capability. Ships `rhumb/fuelplan/`. No migration. Regulator preset packs and
multi-alternate/ETOPS handling are follow-on changes that extend `FuelPolicy`.

## Open Questions

- Should `plan_fuel` also accept an `OptimizedRoute` via a convenience adapter, or stay
  scalars-only? Leaning a thin optional adapter later, keeping the core scalars-only.
- Contingency default: fixed 5% is the common baseline, but some operators use 3% with an en-route
  alternate or a fixed time. Ship 5% as default, expose both knobs. Revisit with regulator presets.
