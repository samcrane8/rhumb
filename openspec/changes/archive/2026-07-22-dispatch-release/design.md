## Context

The output layer of Phase 2. `route-optimizer` gives the route (ordered fixes, per-leg distances,
total time) and `fuel-planning` gives the `FuelPlan`; this capability renders them into the two
formats the ops world actually consumes. The tech-stack analysis frames it as an *interop*
capability — speaking native formats is what makes an uncertified engine useful before certification
— and notes the ICAO FPL is a rigid, standardized format best implemented to spec and tested against
real examples.

## Goals / Non-Goals

**Goals:**
- Render an ICAO FPL message and a human-readable OFP from an optimized route + fuel plan.
- ICAO Doc 4444 field formatting for speed, level, and estimated elapsed time.
- Alternate-aerodrome handling in both artifacts.
- Pure, dependency-free, reference-validated string formatting.

**Non-Goals:**
- No route or fuel *computation* — this is a renderer; it consumes `OptimizedRoute` and `FuelPlan`.
- No airway designators in field 15 in this cut — direct (`DCT`) routing between fixes, because the
  optimizer result does not yet carry the airway per leg (a later route-optimizer enrichment).
- No full field-10/field-18 equipment/other-info modelling — equipment is a pass-through string;
  only DOF is emitted in field 18.
- No SID/STAR, no message transmission, no regulatory validation/acceptance.

## Decisions

- **Renderer, not computer.** `dispatch-release` takes a `DispatchRequest` bundling the pass-through
  ops inputs (callsign, aircraft/wake, rules, equipment, aerodromes, alternates, off-blocks time,
  cruise speed/level) plus the `OptimizedRoute` and `FuelPlan`. It formats; it never recomputes.
  *Alternative:* recompute EET/fuel here — rejected; single source of truth stays upstream.
- **ICAO field formatting to Doc 4444.** Speed `N` + 4-digit knots (`N0450`); level `F` + 3-digit
  flight level from cruise altitude (`F370`); EET as zero-padded `HHMM` from the route's total time.
  These are small, pure, reference-validated functions.
- **Field 15 = enroute fixes, DCT-joined.** Speed+level, then the route's enroute fixes
  (`route.fixes[1:-1]` — endpoints are the departure/destination aerodromes) separated by `DCT`;
  `DCT` alone when there are no enroute fixes. Airway designators are deferred (see Non-Goals).
- **FPL message assembled to the parenthesised Doc 4444 shape** (fields 7–9,10,13,15,16,18), with a
  single aircraft (`1/…`) this cut and `DOF/` derived from the off-blocks date. Departure carries the
  off-blocks `HHMM`; field 16 carries destination + total EET + alternate(s).
- **OFP is a stable, human-readable text block** — route arrow, distance, cruise, EET, the full fuel
  breakdown from `FuelPlan`, and the alternate — designed to be readable and testable (assert it
  contains the key figures), not a fixed columnar form yet.
- **Alternate handling is explicit.** Zero alternates → field 16 omits the alternate and the OFP
  states none; one or more → listed in field 16 and shown in the OFP.

## Risks / Trade-offs

- **Real-world FPL acceptance** → Mitigation: implement to Doc 4444 conventions and test against
  worked examples; scope explicitly excludes regulatory acceptance (uncertified).
- **Endpoint assumption for field 15** (`fixes[0]`/`fixes[-1]` are the aerodromes) → Mitigation:
  document the assumption; the `DispatchRequest` carries departure/destination ICAO codes explicitly
  so the aerodrome fields never depend on the route fixes.
- **DCT-only routing loses airway designators** → Mitigation: acceptable for free-route/direct
  representation now; revisit once the optimizer result carries per-leg airway ids.

## Migration Plan

Greenfield capability. Ships `rhumb/dispatch/`. No migration. Airway designators, richer field-18,
and a columnar OFP are follow-on refinements.

## Open Questions

- Airway vs. DCT in field 15: add once `route-optimizer`'s result carries the airway per leg — worth
  a small optimizer enrichment, or keep DCT? Leaning enrich the result later.
- OFP format: freeform text now; adopt a recognised columnar OFP layout (e.g. an LIDO/Jeppesen-style
  block) when a real consumer needs it.
