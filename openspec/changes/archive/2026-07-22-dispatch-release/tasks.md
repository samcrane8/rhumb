## 1. Package setup

- [x] 1.1 Create the `rhumb/dispatch/` package with a public `__init__` (pure stdlib, no runtime deps)

## 2. Inputs

- [x] 2.1 Implement `DispatchRequest` (callsign, aircraft type, wake category, flight rules/type, equipment, departure, destination, alternates, off-blocks time, cruise TAS/level, route, fuel plan)

## 3. ICAO field formatting

- [x] 3.1 Implement `format_speed(tas_kt)` -> `N####`
- [x] 3.2 Implement `format_level(altitude_ft)` -> `F###`
- [x] 3.3 Implement `format_eet(seconds)` -> `HHMM`

## 4. ICAO FPL

- [x] 4.1 Implement field 15 route (speed+level + enroute fixes via `fixes[1:-1]`, DCT-joined; direct when none)
- [x] 4.2 Implement `to_icao_fpl(request)` assembling fields 7-9,10,13,15,16,18 with departure+EOBT, destination+EET, alternate(s), DOF

## 5. Operational flight plan

- [x] 5.1 Implement `to_ofp(request)` — callsign, route arrow, total distance, cruise, EET, full fuel breakdown, alternate

## 6. Tests & validation

- [x] 6.1 Write tests covering every scenario in `specs/dispatch-release/spec.md`
- [x] 6.2 Add a worked-example FPL test (EGLL->KJFK, alternate KBOS) asserting the assembled fields
- [x] 6.3 Add the no-alternate case for both FPL and OFP; assert field 15 excludes the destination as an enroute fix
- [x] 6.4 Ensure `pytest` passes the 90% coverage gate
- [x] 6.5 Run `openspec validate dispatch-release` and confirm the change passes
