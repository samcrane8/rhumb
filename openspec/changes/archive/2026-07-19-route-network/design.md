## Context

This capability defines the boundary the entire open-core monetization strategy rides on. The
tech-stack analysis calls it the most strategically-loaded component and flags two hard risks:
(1) open navdata is *incomplete and not certifiable*, so the interface must express **provenance,
AIRAC validity, and coverage gaps as first-class**, not gloss over them; and (2) **licence
hygiene** — the obvious open source (OpenAIP) is CC BY-NC-SA (non-commercial) and cannot be
bundled, so the interface must carry licence and keep a CC0 default separable from opt-in
sources. The design goal is therefore an interface that is *right* before any real dataset is
wired in — because `navdata-integration` (Phase 4, licensed adapters) and `utm-routing` (Phase 3)
will both stress-test it.

## Goals / Non-Goals

**Goals:**
- A pure, dependency-free navdata graph model: `Fix`, `Airway`, `RouteNetwork`.
- Neighbour queries with great-circle distances — the primitive `route-optimizer` searches over.
- Free-route airspace as a first-class alternative to airway connectivity.
- A `NavdataSource` interface with an in-memory default, so consumers never depend on a dataset.
- Provenance, licence, AIRAC cycle validity, and coverage expressed as first-class metadata.

**Non-Goals:**
- **No concrete external-data adapters in this change.** OurAirports CSV, OpenAIP, and licensed
  navdata are follow-on changes/optional extras behind `NavdataSource` — this change gets the
  interface and model right first.
- No pathfinding/optimization — that is `route-optimizer`; this only provides the graph and
  neighbour queries.
- No procedures (SIDs/STARs/approaches) or vertical/altitude airway restrictions in this cut.
- No one-way airway directionality yet (see open questions); airways are bidirectional for now.

## Decisions

- **A distinct `Fix` type, not `flightplan-model`'s `Waypoint`.** A `Fix` is a *navdata* entity
  (identifier + position + kind: waypoint/navaid/airport); a `Waypoint` is a *plan* element. Keep
  the concerns separate; a plan can be built by resolving fixes to waypoints. *Alternative:*
  reuse `Waypoint` — rejected to avoid coupling navdata semantics into the plan model.
- **Graph as adjacency built at construction.** `RouteNetwork` precomputes an adjacency map
  `fix_id -> [Segment(neighbour_id, airway_id | None, distance)]` from the airways (and free-route
  regions). Great-circle distances come from `geo-primitives`. Constructing rejects an airway that
  references an unknown fix, so coverage gaps surface at load, not mid-search. *Alternative:*
  lazy/on-demand neighbour computation — deferred; eager is simpler and the optimizer wants fast
  repeated neighbour lookups.
- **Airways induce bidirectional segments** between consecutive member fixes; each segment records
  its airway id so a resolved route can name the airway it used.
- **Free-route as a region of member fixes.** A `FreeRouteRegion` makes every pair of its member
  fixes directly connectable (segment with `airway_id = None`), added to the adjacency alongside
  airway segments. This models direct routing without enumerating airways. *Alternative:*
  geometric region boundaries — deferred; a membership set is enough for the first cut and the
  optimizer only needs connectivity.
- **Provenance/AIRAC/licence are first-class metadata on the source and network.** `Provenance`
  (source id, licence, attribution) and `AiracCycle` (cycle id, effective/expiry dates,
  `is_valid_at(date)`) travel with the network. Exposing `licence` is what lets an application
  enforce the firewall (bundle CC0, refuse to bundle NC). *This is the licence-hygiene mechanism,
  not decoration.*
- **Coverage is expressible, not assumed complete.** The source reports a coverage descriptor
  (e.g. region/notes) so an incomplete open dataset is visibly incomplete rather than silently
  wrong — directly serving the "not certifiable, be honest about gaps" constraint.

## Risks / Trade-offs

- **Interface generality unproven until real adapters exist** → Mitigation: model it against the
  known future consumers now (licensed navdata provenance, free-route for UTM corridors); the
  in-memory source plus explicit `NavdataSource` interface is the seam. Revisit when the first
  external adapter lands.
- **Bundling the wrong-licence data is an existential legal risk** → Mitigation: `licence` is a
  required field on `Provenance`; only CC0/public-domain sources are ever bundled defaults; NC and
  restricted sources are opt-in, user-supplied adapters. Enforced socially by the design and
  documented in `docs/licensing.md`.
- **Eager adjacency memory on a global dataset** → Mitigation: fine for regional/in-memory use
  now; the interface lets a lazy or indexed backend replace `RouteNetwork` later without changing
  the optimizer (same isolable-hot-path discipline as elsewhere).

## Migration Plan

Greenfield capability. Ships `rhumb/navdata/` (model + interface + in-memory source). No external
data, no migration. External adapters are separate future changes behind `NavdataSource`.

## Open Questions

- One-way airways and directional restrictions: model as directed segments with a direction flag,
  or keep bidirectional and layer restrictions later? Leaning bidirectional now, directed when a
  real dataset needs it. (→ revisit at first external adapter)
- AIRAC cycle derivation: store effective/expiry explicitly (this change) or compute the 28-day
  cycle calendar from a cycle id? Leaning explicit dates now; a cycle calculator can be added.
- Free-route regions: membership set (this change) vs. geographic boundary polygon (needed once
  `utm-routing` wants geofenced corridors)? Membership now, boundary when `utm-routing` requires.
