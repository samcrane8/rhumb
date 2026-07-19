# Rhumb — Ecosystem & Stack Landscape

*Companion to [`airline-routing-oss-pitch.md`](./airline-routing-oss-pitch.md),
[`ROADMAP.md`](./ROADMAP.md), and [`tech-stack-analysis.md`](./tech-stack-analysis.md) ·
Draft v1 · July 2026*

---

## Purpose & how this fits

The [pitch](./airline-routing-oss-pitch.md) makes the argument in prose ("consolidated
oligopoly, no open operational alternative"). This document is the **structured map behind that
argument**: who exists, at which layer of the flight-planning stack, commercial vs. open-source —
and the **exact empty cells where Rhumb lands**.

Read this to answer: *"For any given piece of the flight-planning problem, what would someone use
today, and what does Rhumb replace or complement?"*

Two orthogonal ways to slice the market — both matter:

- **Market layers** (from the pitch): operational flight planning · network/schedule planning ·
  crew/tail routing. *Rhumb targets Layer 1.*
- **Functional stack** (this doc's spine): the technical layers a Layer-1 planner is built from —
  geodesy → performance → weather → navdata → optimization → dispatch output → API/UX.

The functional-stack view is where "where Rhumb fits" gets concrete, so it's the primary lens
below.

---

## The functional stack — commercial vs. open, layer by layer

Each row is a technical layer of a Layer-1 flight planner. Reading it top-to-bottom is roughly
Rhumb's own [roadmap](./ROADMAP.md) dependency order.

| Stack layer | Commercial / licensed | Open-source (research/hobby) | Rhumb capability |
|---|---|---|---|
| **Geodesy primitives** | (bundled in every commercial tool) | GeographicLib, pyproj, Turf.js, `geographiclib` | ✅ `geo-primitives` |
| **Data model / 4D trajectory** | proprietary internal formats | `traffic` (analysis), ad-hoc | 🔜 `flightplan-model` |
| **Aircraft performance** | **BADA** (EUROCONTROL, licensed), OEM decks (Boeing/Airbus), FlightKeys polars | **OpenAP** (TU Delft), openap-based tools | 🔜 `performance-model` (wraps OpenAP) |
| **Winds / atmosphere** | integrated met feeds (Jeppesen, Lido, Schneider) | GFS/ECMWF open data + cfgrib/xarray, MetPy | 🔜 `wind-model` |
| **Weather hazards** | integrated SIGMET/turbulence/icing feeds | NOAA AWC (aviationweather.gov), MetPy | 🔜 `weather-hazards` |
| **Navdata / airway graph** | **Jeppesen NavData**, **Lido** (the moat), Navigraph | OpenAIP, OurAirports, public AIPs (incomplete) | 🔜 `route-network` (pluggable) |
| **Route/trajectory optimization** | Jeppesen, Lido Flight 4D, **FlightKeys 5D**, N-Flight | **OpenAP.top** (research), BlueSky (ATM sim) | 🔜 `route-optimizer` |
| **Fuel policy / dispatch release** | all commercial planners; ICAO FPL output | ~none production-grade | 🔜 `fuel-planning`, `dispatch-release` |
| **Emissions / sustainability** | add-on modules; consultancy tools | OpenAP emissions, contrail research code | 🔜 `emissions-analytics` |
| **UTM / drone / eVTOL routing** | early-stage vendors; no incumbent | scattered research; no anchor | 🔜 `utm-routing` |
| **API / hosted service** | vendor SaaS (Jeppesen, Lido, FlightKeys) | ~none | 🔜 `api-service` |
| **CLI / tooling** | vendor UIs | SimBrief (free-tier), Little Navmap (sim) | 🔜 `cli` |

Legend: ✅ shipped · 🔜 planned (roadmap phase). "~none" = the genuinely empty cells the pitch is
built around.

**The pattern the table makes visible:** open-source coverage is **strong at the bottom**
(geodesy, performance, raw met data) and **absent in the middle-to-top** (navdata graph,
production optimization, fuel/dispatch, hosted API). Rhumb's job is to **connect the strong open
bottom into a usable whole** through the empty middle — that's the wedge, drawn as a stack.

---

## Commercial products — who owns what (Layer 1–3)

Condensed from the [pitch](./airline-routing-oss-pitch.md); grouped by the three market layers.

### Layer 1 — Operational flight planning (Rhumb's target)

| Product | Owner | Note |
|---|---|---|
| **Jeppesen** (planning + **NavData**) | Boeing | Incumbent giant; *also the dominant navdata vendor* — data + tool in one hand |
| **Lido / Flight 4D** | Lufthansa Systems | Main large-carrier rival; *also a navdata provider* |
| **FlightKeys 5D** | FlightKeys | Modern insurgent; single-pass gate-to-gate trajectory opt on real polars; ~100 customers / ~10,000 aircraft; taking share |
| **N-Flight Planning** | NAVBLUE (Airbus) | Airbus-side equivalent |
| **PPS** | AIR SUPPORT | Business aviation / smaller operators |
| **ForeFlight** | Boeing | GA / bizav strength |
| **Universal** | Universal Weather | Bizav / trip support |

### Layer 2 — Network & schedule planning *(Rhumb: out of scope for now)*

- **Sabre** (Sabre Mosaic, formerly AirVision) — entrenched leader; **IBS Software**, others.

### Layer 3 — Crew & tail assignment *(Rhumb: out of scope for now)*

- **Jeppesen** (ex-Carmen / GE Digital engines) and **Sabre** dominate; Lufthansa Systems, IBS.

**Through-line:** Jeppesen/Boeing, Lufthansa Systems, Sabre, Amadeus, and NAVBLUE own the stack
top to bottom — and, critically, **the same players own both the planning tools and the navdata**.

---

## Open-source projects — the existing bricks

What's actually out there to build on, grouped by where it sits in the functional stack. This is
the raw material for Rhumb's "open the engine" play.

### Anchor projects (aviation-specific, serious)

- **OpenAP** — TU Delft (Junzi Sun), LGPL-3.0. Open aircraft-performance model + Python toolkit
  (thrust, drag, fuel, emissions, kinematics). The credible open **BADA** alternative. **Rhumb's
  `performance-model` dependency.**
- **OpenAP.top** — companion doing open wind/fuel/cost-optimal *single-trajectory* optimization.
  The closest open thing to Layer-1 routing — but built for **sustainability/ATM research, not
  certified dispatch**. Rhumb's `route-optimizer` is the productization of this idea into an
  operator-usable engine.
- **BlueSky** — TU Delft, open-source **air-traffic simulator**. Adjacent (simulation/ATM
  research, not planning) but shares performance/geodesy concerns and community.
- **`traffic` library + OpenSky Network** — open trajectory **data/analysis** tooling
  (historical ADS-B). Adjacent to planning, useful for validation, not a planner.

### Supporting bricks (general-purpose, reusable)

- **Geodesy:** GeographicLib, pyproj, Shapely, Turf.js — Rhumb's `geo-primitives` implements its
  own stdlib-pure spherical core (see [`tech-stack-analysis.md`](./tech-stack-analysis.md)) but
  can promote to these for ellipsoidal accuracy.
- **Weather / met:** open **GFS** (NOAA) and **ECMWF** open data; `cfgrib`/`xarray`/`pygrib`,
  **MetPy**; **aviationweather.gov** (NOAA AWC) for SIGMET/METAR/TAF. Feeds `wind-model` and
  `weather-hazards`.
- **Navdata (open, incomplete):** **OpenAIP**, **OurAirports**, public **AIPs**, X-Plane navdata.
  These are the *default open adapter* for `route-network` — **incomplete and not certifiable**
  (the pitch's key caveat), which is exactly why the licensed-adapter seam exists.
- **Optimization substrate:** networkx, **OR-Tools**, PuLP/CBC, SciPy — candidate solvers for
  `route-optimizer` (decision deferred to its design).

### Hobby / adjacent (not production planning)

- **SimBrief** — hugely popular *flight-sim* dispatch tool (free tier, not open-source); shapes
  user expectations for OFP output.
- **Little Navmap** — open-source flight planner for **simulators** (GPL); great UX reference,
  not real-ops navdata.
- **GitHub "flight-planning" topic** — otherwise glider planners, VFR/METAR tools, sim APIs, toy
  network demos; single-digit stars, none production-grade.

**Bottom line (echoing the pitch):** an emerging open aviation-performance + trajectory-research
stack exists — **OpenAP is the anchor** — but **there is no open-source operational
flight-planning system an operator could dispatch on.** The bricks exist; nobody has laid them
into a usable Layer-1 engine.

---

## Where Rhumb fits — the map

### The empty cell, stated precisely

Rhumb occupies **the intersection that is empty today**:

> **Layer 1** (operational flight planning) × **open-source** × **operator-usable engine**
> (not a research notebook, not a sim tool).

Everything to build it exists as open bricks; no one has assembled them into a coherent,
installable, API-first engine with a *pluggable path to the licensed navdata* that real
operations require.

### Positioning against each neighbor

| Neighbor | Relationship | Rhumb's move |
|---|---|---|
| **Jeppesen / Lido / NAVBLUE** | Incumbents to *erode from below*, not attack head-on | Open the engine; wedge the un-incumbented edge (UTM/eVTOL/sustainability/small operators) |
| **FlightKeys** | The insurgent proof that modern trajectory opt wins — but closed | Be the *open* version of that thesis; community + transparency as the differentiator |
| **OpenAP / OpenAP.top** | *Upstream allies*, not competitors | Depend on OpenAP; productize OpenAP.top's research idea into an operator-usable engine |
| **BADA** | Licensed performance model | Swap-in behind `performance-model`'s interface for those who license it |
| **Jeppesen/Lido NavData** | The moat *and* the monetization seam | Pluggable `route-network`: open OpenAIP default, licensed adapters as the paid `navdata-integration` |
| **SimBrief / Little Navmap** | Sim-world UX references | Borrow OFP/UX expectations; serve *real* ops, not simulators |

### The open-core seam, drawn on the stack

```
   OPEN CORE (Apache-2.0, community magnet)          MONETIZED (the "un-fun parts")
   ┌───────────────────────────────────────┐        ┌──────────────────────────────┐
   │ geo-primitives                         │        │ navdata-integration          │
   │ flightplan-model                       │        │   (licensed Jeppesen/Lido    │
   │ performance-model  (OpenAP)            │◄──────►│    adapters, AIRAC pipeline) │
   │ wind-model  (open GFS/ECMWF)          │  same  │ certification / liability    │
   │ route-network  (OpenAIP default) ─────┼──iface─┤ support / SLAs               │
   │ route-optimizer                        │        │ hosted api-service           │
   │ fuel-planning / dispatch-release       │        └──────────────────────────────┘
   │ emissions-analytics / utm-routing      │
   │ cli                                    │         Wedge segments enter here:
   └───────────────────────────────────────┘         drones/UTM · eVTOL · sustainability
                                                      analytics · small operators
```

The vertical seam — **the same interface with an open default and a licensed adapter** — is the
entire strategy in one line. Every "pluggable" decision in the [roadmap](./ROADMAP.md) and
[tech-stack analysis](./tech-stack-analysis.md) exists to keep that seam clean.

---

## What this map says to pressure-test (ties back to the pitch's open risks)

- **Can open navdata be assembled well enough to be *useful* for the wedge?** — the
  OpenAIP/AIP/OurAirports row is the load-bearing open brick; its real-world completeness for
  UTM/small-operator use is the #1 thing to validate.
- **Is the UTM/eVTOL cell actually a market *now*?** — it's the emptiest cell (no incumbent, no
  open anchor), which is both the opportunity and the risk.
- **Does "open" buy anything if buyers only care about data + liability?** — if navdata and
  certification are all that matter, the open engine's leverage shrinks. The map makes the bet
  explicit: **community adoption of the open middle is what erodes the incumbents' pricing power**;
  if that adoption doesn't materialize, the wedge stays narrow.

---

## Sources & references

- [`airline-routing-oss-pitch.md`](./airline-routing-oss-pitch.md) — market state, sourced product list, OSS landscape
- [`ROADMAP.md`](./ROADMAP.md) — capability→stack-layer mapping
- [`tech-stack-analysis.md`](./tech-stack-analysis.md) — the technology behind each capability
- [OpenAP](https://github.com/junzis/openap) · [OpenAP.top paper](https://www.mdpi.com/2226-4310/9/7/383) · [BlueSky](https://github.com/TUDelft-CNS-ATM/bluesky) · [traffic + OpenSky](https://github.com/xoolive/traffic)
- [OpenAIP](https://www.openaip.net/) · [OurAirports](https://ourairports.com/) · [NOAA Aviation Weather Center](https://aviationweather.gov/)
- Commercial: [Jeppesen NavData](https://ww2.jeppesen.com/navigation-solutions/navdata/) · [Lido Flight 4D](https://www.lhsystems.com/solutions/operations-control-center/lido-flight-4d) · [FlightKeys](https://www.flightkeys.com/) · [N-Flight Planning](https://www.navblue.aero/product/n-flight-planning/)
