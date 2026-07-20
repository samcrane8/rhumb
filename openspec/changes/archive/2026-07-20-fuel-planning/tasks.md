## 1. Package setup

- [x] 1.1 Create the `rhumb/fuelplan/` package with a public `__init__` (pure stdlib, no runtime deps)

## 2. Fuel policy

- [x] 2.1 Implement `FuelPolicy` (taxi fuel, contingency fraction, contingency min minutes, final-reserve minutes, extra fuel)
- [x] 2.2 Validate the contingency fraction is within [0, 1] and reject negative parameters

## 3. Fuel plan & computation

- [x] 3.1 Implement `FuelPlan` (taxi, trip, contingency, alternate, final-reserve, extra) with derived `block_kg`, `takeoff_kg`, `minimum_block_kg`
- [x] 3.2 Implement `plan_fuel(trip_fuel_kg, trip_time_s, alternate_fuel_kg, holding_fuel_flow_kgs, policy)`
- [x] 3.3 Contingency = max(fraction * trip, holding_flow * contingency_min_minutes); final reserve = holding_flow * reserve_minutes
- [x] 3.4 Validate non-negative inputs

## 4. Weight feasibility

- [x] 4.1 Implement `takeoff_weight_kg(oew_kg, payload_kg, takeoff_fuel_kg)`
- [x] 4.2 Implement `is_takeoff_feasible(...)` against maximum takeoff weight
- [x] 4.3 Implement `max_payload_kg(mtow_kg, oew_kg, takeoff_fuel_kg)`

## 5. Tests & validation

- [x] 5.1 Write tests covering every scenario in `specs/fuel-planning/spec.md`
- [x] 5.2 Add a reference worked-example test (known trip/alternate/reserve → expected block)
- [x] 5.3 Add validation tests: bad contingency fraction, negative inputs; time-based vs percentage contingency; no-alternate case
- [x] 5.4 Ensure `pytest` passes the 90% coverage gate
- [x] 5.5 Run `openspec validate fuel-planning` and confirm the change passes
