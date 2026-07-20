## Why

`route-optimizer` gives the trip fuel and time for the planned route, but an operator cannot
dispatch on trip fuel alone — a flight must carry taxi, contingency, alternate, and final-reserve
fuel, and the resulting weight must fit under the aircraft's limits. This capability turns an
optimized route (plus an optimized diversion to the alternate) into a defensible, rule-configurable
fuel plan and checks takeoff-weight feasibility. It is pure computation on optimizer output — no new
dependencies — but it is correctness-critical, so it is validated against worked fuel-planning
examples.

## What Changes

- Introduce a `fuel-planning` capability: a configurable fuel policy plus the computation of a full
  fuel breakdown and takeoff-weight feasibility.
- `FuelPolicy` — configurable rules: taxi fuel, contingency (a fraction of trip fuel or a
  time-based minimum), final-reserve minutes, and discretionary extra fuel.
- `FuelPlan` — the computed breakdown: taxi, trip, contingency, alternate, final-reserve, and extra
  fuel, with the block total and takeoff fuel derived from them.
- Fuel computation — `plan_fuel(...)` combining the optimized trip fuel/time, an alternate fuel
  figure, a holding fuel flow, and a policy into a `FuelPlan`.
- Weight feasibility — takeoff weight from operating empty weight, payload, and takeoff fuel; a
  feasibility check against maximum takeoff weight; and the maximum payload derivable from it.

## Capabilities

### New Capabilities
- `fuel-planning`: Rule-configurable fuel policy and breakdown (taxi / trip / contingency /
  alternate / final-reserve / extra, block and takeoff totals) plus takeoff-weight and payload
  feasibility, computed from optimizer output.

### Modified Capabilities
<!-- None. Consumes route-optimizer output values; does not change its requirements. -->

## Impact

- **New code:** a `rhumb/fuelplan/` package (policy, plan, weight checks).
- **Depends on:** `route-optimizer` (trip and alternate fuel/time). Decoupled at the numbers: it
  takes fuel/time scalars, so the caller optimizes the main route and the diversion separately and
  feeds both in.
- **Dependencies:** none — pure stdlib computation.
- **Downstream:** the `FuelPlan` feeds `dispatch-release` (the operational flight plan and fuel
  figures on the release).
- **Units:** fuel in kilograms, time in seconds, weights in kilograms — consistent with the
  upstream capabilities. Holding fuel flow (kg/s) is supplied by the caller (from
  `performance-model` at holding conditions), not computed here.
