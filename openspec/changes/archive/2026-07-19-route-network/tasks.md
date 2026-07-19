## 1. Package setup

- [x] 1.1 Create the `rhumb/navdata/` package with a public `__init__` exporting the model, source interface, and in-memory source
- [x] 1.2 Confirm zero runtime dependencies (pure stdlib + `geo-primitives`)

## 2. Model types

- [x] 2.1 Implement `Fix` (identifier, position, kind enum: waypoint/navaid/airport)
- [x] 2.2 Implement `Airway` (name, ordered fix identifiers) with >= 2 fixes validation
- [x] 2.3 Implement `FreeRouteRegion` (name, member fix identifiers)

## 3. Provenance & AIRAC

- [x] 3.1 Implement `Provenance` (source id, licence, attribution)
- [x] 3.2 Implement `AiracCycle` (cycle id, effective date, expiry date) with `is_valid_at(date)`

## 4. Route network graph

- [x] 4.1 Implement `RouteNetwork` construction from fixes + airways (+ free-route regions), building the adjacency map
- [x] 4.2 Implement fix resolution by identifier and rejection of airways referencing unknown fixes
- [x] 4.3 Implement `neighbours(fix_id)` returning segments (neighbour fix, airway id or None, great-circle distance via `geo-primitives`)
- [x] 4.4 Make airway segments bidirectional and add free-route direct segments

## 5. Navdata source interface

- [x] 5.1 Define the `NavdataSource` interface returning a network plus its provenance and AIRAC cycle
- [x] 5.2 Implement `InMemoryNavdataSource` built from explicit fixes/airways/regions and metadata

## 6. Tests & validation

- [x] 6.1 Write tests covering every scenario in `specs/route-network/spec.md`
- [x] 6.2 Add tests for neighbour distances (reference great-circle values), bidirectionality, and free-route directs
- [x] 6.3 Add validation tests: single-fix airway rejected, airway referencing unknown fix rejected, AIRAC in/out of cycle
- [x] 6.4 Ensure `pytest` passes the 90% coverage gate
- [x] 6.5 Run `openspec validate route-network` and confirm the change passes
