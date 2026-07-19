## Why

`route-optimizer` needs a graph to search: the fixes and airways (or free-route directs) a
trajectory can actually follow. This is also, per the tech-stack and licensing analyses, *the
single most strategically-loaded component* — navdata is the incumbents' moat and Rhumb's
monetization seam. Getting the **adapter interface** right (so a CC0 open default and a licensed
source share one API) and making **provenance, AIRAC validity, and coverage gaps first-class** is
what lets the whole open-core plan work. This change builds that model and interface; concrete
external-data adapters follow behind it.

## What Changes

- Introduce a `route-network` capability: a navdata graph model plus a pluggable source interface.
- `Fix` — a navigation fix (waypoint / navaid / airport) with an identifier and WGS-84 position.
- `Airway` — a named airway as an ordered sequence of fixes, inducing bidirectional segments
  between consecutive fixes.
- `RouteNetwork` — a graph built from fixes and airways that resolves a fix by identifier and
  yields the neighbours of a fix with the connecting airway and great-circle distance.
- Free-route airspace — within a designated region, any two member fixes are directly
  connectable, in addition to airway segments.
- `NavdataSource` — the pluggable interface that produces a `RouteNetwork` together with its
  metadata; consumers depend on the interface, not a specific dataset.
- Provenance & AIRAC validity — every network carries its source, licence/attribution, AIRAC
  cycle and effective/expiry dates, and can report validity for a given date; coverage is
  expressible so gaps are visible rather than silent.
- `InMemoryNavdataSource` — the always-available default source built from explicit fixes/airways
  (used for tests, small datasets, and as the interface reference).

## Capabilities

### New Capabilities
- `route-network`: Pluggable airway/free-route navigation graph — `Fix`, `Airway`,
  `RouteNetwork` (neighbours + great-circle distances), free-route regions, a `NavdataSource`
  interface with an in-memory default, and first-class provenance/AIRAC/coverage metadata.

### Modified Capabilities
<!-- None. Consumes geo-primitives; complements flightplan-model without changing it. -->

## Impact

- **New code:** a `rhumb/navdata/` package (model, graph, source interface, in-memory source).
- **Depends on:** `geo-primitives` (positions, great-circle distance).
- **Dependencies:** none — the model and in-memory source are pure stdlib. Concrete external
  adapters (OurAirports CSV, OpenAIP, licensed navdata) come as **later changes / optional
  extras** behind `NavdataSource`, not in this change.
- **Downstream:** provides the searchable graph `route-optimizer` traverses; the provenance/AIRAC
  metadata feeds `dispatch-release` and the licence firewall.
- **Licensing (load-bearing):** the source interface exposes **licence** so a CC0/public-domain
  default (OurAirports/AIPs) can be the bundled adapter while non-commercial (OpenAIP) and
  restricted (BADA-style) sources stay opt-in and user-supplied — never bundled. See
  `docs/licensing.md`.
