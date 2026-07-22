## Why

The engine now computes an optimized route (`route-optimizer`) and a fuel plan (`fuel-planning`),
but those live as in-memory objects. To be *useful* to real operations — before Rhumb is ever
certified — it has to speak the ops world's native formats: the ICAO flight plan (FPL) message that
ATC systems ingest, and a human-readable operational flight plan (OFP) a dispatcher/crew can read.
This capability packages everything already computed into those two standard, shareable artifacts.

## What Changes

- Introduce a `dispatch-release` capability: render an optimized route + fuel plan into an ICAO FPL
  message and an operational flight plan summary.
- `DispatchRequest` — the inputs: callsign, aircraft type/wake category, flight rules/type,
  equipment, departure/destination aerodromes, alternate(s), off-blocks time, cruise speed/level,
  the optimized route, and the fuel plan.
- ICAO field formatting — cruising speed (`N####`), cruising level (`F###`), and estimated elapsed
  time (`HHMM`) formatted to the ICAO Doc 4444 conventions.
- ICAO field 15 route — the route element: speed + level followed by the enroute fixes.
- ICAO FPL message — the assembled parenthesised message with departure + off-blocks time,
  destination + total EET, and alternate(s).
- Operational flight plan summary — a human-readable dispatch text with the route, distance, cruise,
  estimated time, the full fuel breakdown, and the alternate.

## Capabilities

### New Capabilities
- `dispatch-release`: Render an optimized route and fuel plan into standard dispatch artifacts — an
  ICAO flight-plan (FPL) message and a human-readable operational flight plan — with ICAO field
  formatting and alternate handling.

### Modified Capabilities
<!-- None. Consumes route-optimizer and fuel-planning outputs; changes neither. -->

## Impact

- **New code:** a `rhumb/dispatch/` package (ICAO formatting + FPL assembly + OFP rendering).
- **Depends on:** `route-optimizer` (`OptimizedRoute` — enroute fixes, total time, distances),
  `fuel-planning` (`FuelPlan`), `geo-primitives`/`flightplan-model` (positions/units).
- **Dependencies:** none — pure string formatting.
- **Downstream:** the CLI (`cli`, Phase 4) will surface these; the OFP is the natural demo artifact
  after "we can optimize a route."
- **Not certified:** ICAO FPL is implemented to the Doc 4444 conventions for the fields Rhumb can
  populate and validated against worked examples; regulatory acceptance is out of scope.
