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
| **Aircraft performance** | **BADA** (EUROCONTROL, restricted-licence datasets; open `pyBADA` code), OEM decks (Boeing/Airbus), FlightKeys polars | **OpenAP** (TU Delft, LGPL-3.0), openap-based tools | 🔜 `performance-model` (wraps OpenAP) |
| **Winds / atmosphere** | integrated met feeds (Jeppesen, Lido, Schneider) | GFS/ECMWF open data + cfgrib/xarray, MetPy | 🔜 `wind-model` |
| **Weather hazards** | integrated SIGMET/turbulence/icing feeds | NOAA AWC (aviationweather.gov), MetPy | 🔜 `weather-hazards` |
| **Navdata / airway graph** | **Jeppesen NavData**, **Lido** (the moat), Navigraph | OpenAIP (CC BY-NC-SA — *non-commercial*), OurAirports (CC0), public AIPs (incomplete) | 🔜 `route-network` (pluggable) |
| **Route/trajectory optimization** | Jeppesen, Lido Flight 4D, **FlightKeys 5D**, N-Flight | **OpenAP.top / `opentop`** (LGPL-3.0, research), BlueSky (GPL-3.0, ATM sim) | 🔜 `route-optimizer` |
| **Fuel policy / dispatch release** | all commercial planners; ICAO FPL output | ~none production-grade | 🔜 `fuel-planning`, `dispatch-release` |
| **Emissions / sustainability** | add-on modules; consultancy tools | OpenAP emissions, contrail research code | 🔜 `emissions-analytics` |
| **UTM / drone / eVTOL routing** | early-stage vendors; no incumbent | scattered research; no anchor | 🔜 `utm-routing` |
| **API / hosted service** | vendor SaaS (Jeppesen, Lido, FlightKeys) | ~none | 🔜 `api-service` |
| **CLI / tooling** | vendor UIs | SimBrief (free-tier, not OSS), Little Navmap (GPL-3.0, sim) | 🔜 `cli` |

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
| **Jeppesen** (planning + **NavData**) | Jeppesen ForeFlight (Thoma Bravo)† | Incumbent giant; *also the dominant navdata vendor* — data + tool in one hand |
| **Lido / Flight 4D** | Lufthansa Systems | Main large-carrier rival; *also a navdata provider* |
| **FlightKeys 5D** | FlightKeys (Insight Partners-backed)‡ | Modern insurgent; single-pass gate-to-gate trajectory opt on real polars; ~380k flight plans/day per the vendor; taking share |
| **N-Flight Planning** | NAVBLUE (Airbus) | Airbus-side equivalent |
| **PPS** | AIR SUPPORT | Business aviation / smaller operators |
| **ForeFlight** | Jeppesen ForeFlight (Thoma Bravo)† | GA / bizav strength |
| **Universal** | Universal Weather | Bizav / trip support |

> † **Ownership change (verify against the pitch):** Boeing sold Jeppesen, ForeFlight, AerData
> and OzRunways to **Thoma Bravo** for ~$10.55B — announced 22 Apr 2025, closed 3 Nov 2025 —
> now the standalone company **Jeppesen ForeFlight**. The [pitch](./airline-routing-oss-pitch.md)
> still attributes both to "Boeing" (pre-sale framing); it should be updated. This does **not**
> change the strategic point: the same owner holds both the dominant planning tool *and* the
> dominant navdata.
>
> ‡ FlightKeys took a strategic growth investment from **Insight Partners** (2024). The pitch's
> "~100 customers / ~10,000 aircraft" figure is unverified here; the vendor publicly cites
> ~380,000 flight plans/day and named customers including American, Southwest, Air Canada,
> JetBlue, Envoy, and SmartLynx.

### Layer 2 — Network & schedule planning *(Rhumb: out of scope for now)*

- **Sabre** (Sabre Mosaic, formerly AirVision) — entrenched leader; **IBS Software**, others.

### Layer 3 — Crew & tail assignment *(Rhumb: out of scope for now)*

- **Jeppesen** (ex-Carmen / GE Digital engines) and **Sabre** dominate; Lufthansa Systems, IBS.

**Through-line:** Jeppesen ForeFlight, Lufthansa Systems, Sabre, Amadeus, and NAVBLUE own the
stack top to bottom — and, critically, **the same players own both the planning tools and the
navdata**.

---

## Open-source projects — the existing bricks

What's actually out there to build on, grouped by where it sits in the functional stack. This is
the raw material for Rhumb's "open the engine" play.

### Anchor projects (aviation-specific, serious)

- **OpenAP** — TU Delft (Junzi Sun, Jacco Hoekstra, Joost Ellerbroek), **LGPL-3.0** (repo
  `TUDelft-CNS-ATM/openap`, mirror `junzis/openap`). Open aircraft-performance model + Python
  toolkit (thrust, drag, fuel, emissions, kinematics). The credible open **BADA** alternative.
  **Rhumb's `performance-model` dependency.**
- **OpenAP.top** (now the **`opentop`** package, **LGPL-3.0**) — companion doing open
  wind/fuel/cost-optimal *single-trajectory* optimization via nonlinear optimal control (direct
  collocation), with contrail/weather-cost support. The closest open thing to Layer-1 routing —
  but built for **sustainability/ATM research, not certified dispatch**. Rhumb's
  `route-optimizer` is the productization of this idea into an operator-usable engine.
- **BlueSky** — TU Delft (Hoekstra & Ellerbroek), **GPL-3.0**, open-source **air-traffic
  simulator**. Adjacent (simulation/ATM research, not planning) but shares performance/geodesy
  concerns and community.
- **`traffic` library + OpenSky Network** — open trajectory **data/analysis** tooling
  (historical ADS-B). Adjacent to planning, useful for validation, not a planner.

### Supporting bricks (general-purpose, reusable)

- **Geodesy:** GeographicLib, pyproj, Shapely, Turf.js — Rhumb's `geo-primitives` implements its
  own stdlib-pure spherical core (see [`tech-stack-analysis.md`](./tech-stack-analysis.md)) but
  can promote to these for ellipsoidal accuracy.
- **Weather / met:** open **GFS** (NOAA) and **ECMWF** open data; `cfgrib`/`xarray`/`pygrib`,
  **MetPy**; **aviationweather.gov** (NOAA AWC) for SIGMET/METAR/TAF. Feeds `wind-model` and
  `weather-hazards`.
- **Navdata (open, incomplete):** **OurAirports** (**CC0 / public domain** — cleanest to embed),
  **OpenAIP** (**CC BY-NC-SA** — *non-commercial by default*; commercial licence available on
  request), public **AIPs**, X-Plane navdata. Candidate *default open adapters* for
  `route-network` — **incomplete and not certifiable** (the pitch's key caveat), which is exactly
  why the licensed-adapter seam exists.
  > ⚠️ **Licence watch-point for the open-core plan:** OpenAIP's default CC BY-NC-SA
  > *non-commercial* clause is incompatible with Rhumb's Apache-2.0, commercially-usable engine
  > *if bundled*. The pluggable `route-network` boundary is what keeps this clean — ship
  > CC0/public-domain sources (OurAirports, public AIPs) as the bundled default, and treat
  > OpenAIP as an *opt-in* adapter the user supplies under their own licence. Settle this
  > explicitly in `route-network`'s design.
- **Optimization substrate:** networkx, **OR-Tools**, PuLP/CBC, SciPy — candidate solvers for
  `route-optimizer` (decision deferred to its design).

### Hobby / adjacent (not production planning)

- **SimBrief** — hugely popular *flight-sim* dispatch tool (free tier, not open-source); shapes
  user expectations for OFP output.
- **Little Navmap** — open-source flight planner for **simulators** (GPL-3.0, `albar965/littlenavmap`);
  great UX reference, not real-ops navdata.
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
| **Jeppesen/Lido NavData** | The moat *and* the monetization seam | Pluggable `route-network`: public-domain default (OurAirports/AIPs), licensed adapters as the paid `navdata-integration` |
| **SimBrief / Little Navmap** | Sim-world UX references | Borrow OFP/UX expectations; serve *real* ops, not simulators |

### The open-core seam, drawn on the stack

```
   OPEN CORE (Apache-2.0, community magnet)          MONETIZED (the "un-fun parts")
   ┌───────────────────────────────────────┐        ┌──────────────────────────────┐
   │ geo-primitives                         │        │ navdata-integration          │
   │ flightplan-model                       │        │   (licensed Jeppesen/Lido    │
   │ performance-model  (OpenAP)            │◄──────►│    adapters, AIRAC pipeline) │
   │ wind-model  (open GFS/ECMWF)          │  same  │ certification / liability    │
   │ route-network  (OurAirports/AIP dflt)─┼──iface─┤ support / SLAs               │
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

## Sources & verification

External facts below were verified against primary/authoritative sources on **2026-07-18**.
Licences and ownership change over time — re-check before relying on them for a commercial or
legal decision.

**Internal docs**
- [`airline-routing-oss-pitch.md`](./airline-routing-oss-pitch.md) — market state, product list, OSS landscape
- [`ROADMAP.md`](./ROADMAP.md) — capability→stack-layer mapping
- [`tech-stack-analysis.md`](./tech-stack-analysis.md) — the technology behind each capability

**Market sizing** *(confirmed: US$734.98M (2023) → US$1.29B (2031), 7.3% CAGR)*
- [Flight Planning Software Market — The Insight Partners](https://www.theinsightpartners.com/reports/flight-planning-software-market)
  · [press release](https://www.prnewswire.co.uk/news-releases/flight-planning-software-market-skyrockets-to-1-29-billion-by-2031-dominated-by-tech-giants---amadeus-it-group-sa-collins-aerospace-and-cae-inc--the-insight-partners-302319568.html)

**Open-source projects & licences** *(all verified)*
- OpenAP — LGPL-3.0: [github.com/TUDelft-CNS-ATM/openap](https://github.com/TUDelft-CNS-ATM/openap) · [mirror](https://github.com/junzis/openap) · [handbook](https://openap.dev/) · [paper (Aerospace 2020, 7(8):104)](https://research.tudelft.nl/en/publications/openap-an-open-source-aircraft-performance-model-for-air-transpor/)
- OpenAP.top / `opentop` — LGPL-3.0: [github.com/junzis/openap-top](https://github.com/junzis/openap-top) · [paper (Aerospace 2022, 9(7):383)](https://www.mdpi.com/2226-4310/9/7/383)
- BlueSky — GPL-3.0: [github.com/TUDelft-CNS-ATM/bluesky](https://github.com/TUDelft-CNS-ATM/bluesky)
- `traffic` + OpenSky: [github.com/xoolive/traffic](https://github.com/xoolive/traffic)
- OurAirports — CC0/public domain: [ourairports.com/data](https://ourairports.com/data/)
- OpenAIP — CC BY-NC-SA (non-commercial default): [openaip.net/legal](https://www.openaip.net/legal)
- Little Navmap — GPL-3.0: [github.com/albar965/littlenavmap](https://github.com/albar965/littlenavmap)
- NOAA Aviation Weather Center: [aviationweather.gov](https://aviationweather.gov/)

**Performance-model licensing (BADA)**
- BADA datasets require a restricted EUROCONTROL licence; model specs + `pyBADA` code are open: [eurocontrol.int/model/bada](https://www.eurocontrol.int/model/bada) · [github.com/eurocontrol-bada](https://github.com/eurocontrol-bada)

**Commercial products & ownership**
- Boeing → Thoma Bravo sale of Jeppesen/ForeFlight (~$10.55B; announced 22 Apr 2025, closed 3 Nov 2025): [Aviation Week](https://aviationweek.com/air-transport/aircraft-propulsion/boeing-sells-jeppesen-foreflight-others-106b) · [AeroTime](https://www.aerotime.aero/articles/boeing-thoma-bravo-jeppesen-sale-closes) · [Jeppesen ForeFlight](https://www.jeppesenforeflight.com/)
- [Jeppesen NavData](https://ww2.jeppesen.com/navigation-solutions/navdata/) · [Lido Flight 4D](https://www.lhsystems.com/solutions/operations-control-center/lido-flight-4d) · [N-Flight Planning (NAVBLUE)](https://www.navblue.aero/product/n-flight-planning/)
- FlightKeys — [flightkeys.com](https://www.flightkeys.com/) · [Insight Partners investment (2024)](https://www.prnewswire.com/news-releases/flightkeys-announces-strategic-growth-investment-from-insight-partners-302253741.html)
- [Sabre — Network Planning & Optimization](https://www.sabre.com/products/suites/network-planning-and-optimization/)
