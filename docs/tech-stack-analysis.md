# Rhumb — Tech Stack Analysis

*Companion to [`airline-routing-oss-pitch.md`](./airline-routing-oss-pitch.md) and
[`ROADMAP.md`](./ROADMAP.md) · Draft v1 · July 2026*

---

## Purpose & how this fits

The [pitch](./airline-routing-oss-pitch.md) argues **why** Rhumb exists (an open-core wedge
into a navdata-gated, certification-walled oligopoly). The [roadmap](./ROADMAP.md) sequences
**what** gets built and in what order (the OpenSpec capability graph). This document covers
the third question — **what we build it with, and why** — and checks that every technology
choice actually serves the strategy rather than fighting it.

It is deliberately *analysis*, not a mandate: individual decisions are ratified per-capability
through OpenSpec `design.md` files (see [`geo-primitives/design.md`](../openspec/changes/geo-primitives/design.md)
for the pattern). This doc is the connective tissue — the place to see the whole stack at once
and catch a choice in one capability that undermines another.

**The strategic constraints every tech choice must respect** (from the pitch):

1. **Community magnet.** The open engine has to be *easy to install, read, and contribute to*
   — the pitch's entire moat-eroding thesis depends on researchers, consultancies, and small
   operators adopting it. Friction here kills the wedge.
2. **Pluggable data boundary.** Navdata (and to a lesser extent winds/weather) is the
   incumbents' moat and our monetization seam. Every data dependency must sit behind a swap-in
   interface so the *open* default and the *licensed* adapter share one API.
3. **No premature productization tax.** We are pre-revenue and pre-optimizer. The stack should
   favor simplicity and iteration speed now, with clearly-marked seams where performance or
   enterprise concerns get addressed *later* — not upfront complexity paid before it earns out.
4. **Credibility by accuracy.** Against certified incumbents, an uncertified open tool earns
   trust through *verifiable correctness* — reference-validated numerics, reproducible results,
   transparent models — not features.

---

## Stack at a glance

| Layer | Choice | Status | Strategic driver |
|---|---|---|---|
| **Language / runtime** | Python 3.11+ floor; dev pinned `3.13`; CI matrix = supported set | ✅ decided (`pyproject.toml`, `CLAUDE.md`) | Community magnet; OpenAP ecosystem |
| **Packaging / build** | Hatchling build + PyPI, single `rhumb` package | ✅ decided | Namespace lock; low-friction install |
| **Dependency mgmt** | uv (`uv.lock` committed, `uv sync --locked` in CI); extras for heavy/licensed deps | ✅ decided (`CLAUDE.md`) | Reproducibility; dependency-free core |
| **Geo core** | Pure stdlib (`math`), spherical WGS-84 | ✅ shipped (`rhumb/geo`) | Zero-dependency foundation; accuracy |
| **Aircraft performance** | OpenAP (LGPL-3.0), wrapped behind interface | 🔜 Phase 1 | Open BADA alternative; swappable to licensed |
| **Winds / atmosphere** | GRIB2 ingestion + interpolation | 🔜 Phase 1 | Standard met format; biggest fuel lever |
| **Navdata / route graph** | Pluggable adapter; public-domain default (OurAirports/AIPs) | 🔜 Phase 1 | *The* moat/monetization boundary |
| **Optimization** | OR stack (graph search + MILP/solver) | 🔜 Phase 1 | Core deliverable; published algorithms |
| **Output formats** | ICAO FPL + OFP; internal JSON schema | 🔜 Phase 2 | Interop with real ops; shareable artifacts |
| **API surface** | REST (+ optional gRPC) | 🔜 Phase 4 | Primary commercial surface |
| **CLI** | Python-native CLI | 🔜 Phase 4 | Adoption & scripting |
| **Testing / CI** | pytest + 90% coverage gate (`--cov-fail-under=90`); spec-scenario tests; reference-value validation | ✅ enforced (`CLAUDE.md`, CI) | Credibility-by-accuracy |
| **License model** | Apache-2.0 core; licensed adapters separate | ✅ decided | Open-core seam |

Legend: ✅ decided/shipped · 🔜 planned, mapped to a roadmap phase.

---

## Foundational choices (cross-cutting)

### Language: Python 3.11+

**Decision (ratified in `geo-primitives/design.md`).** Python is effectively pre-decided by the
pitch: the `rhumb` PyPI namespace is Python, and the anchor Phase-1 dependency **OpenAP** is a
Python toolkit. The research/academic community the pitch wedges into lives in Python + Jupyter.

- **Serves constraint #1 (community magnet):** lowest-friction language for the target
  audience; `pip install rhumb` is the whole onboarding story.
- **Serves constraint #4 (credibility):** readable numerics — a reviewer can audit the
  great-circle math directly, which matters when you're asking people to trust an uncertified
  engine.
- **The known trade-off — performance.** Python is slow for the tight loops a real
  `route-optimizer` will hit (graph search over a large airway network, per-leg performance
  integration). The design doc already names the mitigation: **a Rust core with Python
  bindings is deferred, not rejected** — revisit "if profiling demands it," behind the same
  API. This is the right call under constraint #3: don't pay the FFI/build-complexity tax
  before the optimizer even exists.

> **Watch-point.** The optimizer (Phase 1) is where Python's performance ceiling gets real.
> The stack should keep the hot numeric paths (performance integration, wind interpolation,
> graph relaxation) *isolable* so they can drop to NumPy-vectorized, Numba, or a Rust/PyO3
> extension without reshaping callers. Flag this in `route-optimizer`'s design.

### Packaging: Hatchling, single `rhumb` package, PyPI

**Decision (`pyproject.toml`).** Hatchling build backend, Apache-2.0, one importable `rhumb`
package with submodules (`rhumb.geo`, and later `rhumb.performance`, `rhumb.wind`, …).

- The `geo-primitives` open question ("`rhumb.geo` submodule vs. standalone `rhumb-geo`
  distribution") was resolved toward **a single package with submodules**. Good default: one
  install, one version, one namespace to defend — matches the pitch's "claim the `rhumb`
  PyPI/GitHub name early" directive.
- **Re-examine at Phase 4.** When `navdata-integration` ships licensed adapters, those cannot
  live in the Apache-2.0 core. Expect a split then: open `rhumb` on PyPI + separately-licensed
  `rhumb-navdata-*` adapter packages installed as extras. The monorepo-of-namespaced-packages
  pattern (or optional-dependency extras) is the natural landing spot; no need to pre-split now.

### Dependency discipline

**Observed policy:** `geo-primitives` has **zero runtime dependencies** (pure `math`). This is a
deliberate, strategically-sound stance for the foundation: the primitives everything else builds
on carry no supply-chain, no version-pin friction, no install weight.

- **Serves constraint #1 & #4:** a dependency-free core is trivially auditable and installs
  anywhere.
- **The gradient to hold:** dependencies should enter *by layer, at the layer that needs them* —
  NumPy/xarray/cfgrib arrive with `wind-model`, OpenAP with `performance-model`, a solver with
  `route-optimizer`, a web framework only at `api-service`. Keep them as **optional extras**
  (`pip install rhumb[wind]`, `rhumb[optimize]`) so a user who only wants geodesy never pulls
  the met stack. This directly preserves the community-magnet property as the engine grows.

### License model: Apache-2.0 core, the open-core seam

- Core is **Apache-2.0** (permissive) — maximizes adoption and commercial embedding, which is
  what a community-magnet wants.
- **OpenAP is LGPL-3.0.** Wrapping it behind the `performance-model` interface (as the roadmap
  specifies) keeps the copyleft boundary clean: Rhumb *depends on* OpenAP rather than
  vendoring it, and the swappable interface means a licensed/permissive performance model can
  replace it. **Confirm the LGPL dynamic-linking posture explicitly in `performance-model`'s
  design** — it's the one license interaction that needs care.
- Licensed navdata/BADA adapters live **outside** the Apache core (Phase 4). The interface-first
  design across the roadmap is what makes this clean: every proprietary thing is an adapter, not
  a fork.

---

## Per-capability stack notes

Mapped to the [roadmap](./ROADMAP.md) phases. Each entry: the tech choice, the strategic
driver, and the open risk to settle in that capability's OpenSpec `design.md`.

### Phase 0 — Foundations

**`geo-primitives`** — *pure stdlib, spherical WGS-84.* ✅ Shipped.
Distance/bearing/interpolation/cross-track on a spherical earth (mean radius 6 371 008.8 m),
nautical-mile default units, `(lat, lon)` decimal-degree `Coordinate` type validated at
construction. Ellipsoidal geodesy (Vincenty/Karney) deferred behind the module boundary.
*Fit:* textbook constraint-#4 execution — pure, reference-validated, ~0.3–0.5% documented
worst-case error, no dependencies. *Risk to track:* if a wedge segment (e.g. precise UTM
corridors) needs sub-0.1% distance accuracy, the ellipsoidal backend gets promoted — the API
was designed to absorb that.

**`flightplan-model`** — *typed data model + stable internal JSON schema.*
Waypoint/leg/route/4D-trajectory types with explicit units; aircraft/flight context; JSON
serialization. *Tech note:* prefer `dataclasses` (stdlib) or Pydantic — **decide deliberately**.
Pydantic buys validation + JSON schema generation (useful for the eventual `api-service`) at the
cost of a heavy dependency in the core model everything imports. Given the dependency-discipline
policy, lean stdlib `dataclasses` + a hand-owned JSON schema, and let `api-service` add its own
(Pydantic/msgspec) boundary at the edge. *This is a genuine fork in the road — settle it in
`flightplan-model`'s design.*

### Phase 1 — The open engine

**`performance-model`** — *OpenAP behind a swappable interface.* The pitch's anchor. Wrap
OpenAP for thrust/drag/fuel/emissions; clean interface so BADA (licensed) drops in. *Fit:* this
IS the moat-eroder. *Risks:* (1) LGPL boundary — see license section; (2) OpenAP's aircraft-type
coverage vs. what the wedge segments fly; (3) eVTOL/drone profiles (Phase 3 `utm-routing`) must
fit the same interface — validate the interface is general enough *now*, not after it ossifies.

**`wind-model`** — *GRIB2 ingestion + interpolation, ISA fallback.* *Tech note:* GRIB2 is the
right (standard) format, but the Python GRIB story is a real dependency decision — `cfgrib` +
`xarray` (ecosystem-standard, pulls eccodes/C libs) vs. `pygrib` vs. lighter custom parsing.
This is the first *heavy* dependency in the stack; keep it an optional extra
(`rhumb[wind]`). *Fit:* wind is the biggest fuel lever, so accuracy of interpolation is a
constraint-#4 concern — validate against known winds-aloft. *Risk:* GRIB C-library install
friction (eccodes) is exactly the community-magnet-eroding kind of pain — prefer the
easiest-to-install viable parser and document it.

**`route-network`** — *pluggable navdata adapter, public-domain default.* **The single most
strategically-loaded component.** The airway/waypoint graph behind a pluggable source; licensed
adapters (Phase 4) behind the same interface; AIRAC-cycle awareness. *Fit:* this is constraint #2
made concrete — get the adapter interface right and the whole open-core monetization seam works;
get it wrong and licensed navdata can't slot in cleanly. *Risks:* (1) open navdata is *incomplete
and not certifiable* (flagged in the pitch) — the interface must express **data provenance, AIRAC
validity, and coverage gaps** as first-class. (2) **Licence hygiene:** the obvious open source,
**OpenAIP, is CC BY-NC-SA (non-commercial)** — incompatible with Rhumb's Apache-2.0 commercial
use if bundled. Ship a **CC0/public-domain default** (OurAirports, public AIPs); make OpenAIP an
*opt-in, user-supplied* adapter, not a bundled one. See
[`ecosystem-stack.md`](./ecosystem-stack.md) for the licence detail.

**`route-optimizer`** — *OR stack: graph search + MILP/continuous optimization.* The core
deliverable. Lateral optimization over the network + vertical/step-climb + cost-index; pluggable
objective. *Tech note:* algorithms are published (the pitch says so); the choice is the solver
substrate — networkx/custom Dijkstra/A* for lateral; an open MILP/NLP solver (OR-Tools, PuLP +
CBC, or SciPy) for the harder pieces. **This is where Python performance bites** (see
language watch-point). *Fit:* the thing operators actually want; also where "open reference
implementation with real academic pull" (pitch) is won. *Risk:* keep hot loops isolable for a
future native core; pick solvers that are permissively licensed and pip-installable.

### Phase 2 — Dispatch-grade planning

**`fuel-planning`** — *rule-configurable fuel policy.* Pure computation on optimizer output; no
new heavy tech. *Fit:* correctness-critical (constraint #4) — reference against worked
fuel-planning examples.

**`dispatch-release`** — *ICAO FPL + human-readable OFP.* *Tech note:* ICAO FPL is a rigid,
standardized format — implement to spec and test against real examples. This is an *interop*
choice: speaking the ops world's native formats is what makes an uncertified engine *useful*
before it's certified. *Fit:* wedge-enabling.

**`weather-hazards`** — *SIGMET/turbulence/icing ingestion → optimizer constraints.* Reuses the
met-data ingestion muscle from `wind-model`; feeds avoidance constraints back into
`route-optimizer`. *Risk:* hazard formats (SIGMET text, GeoJSON polygons, grids) are messy —
another pluggable-ingestion boundary.

### Phase 3 — Wedge differentiators

**`emissions-analytics`** — *CO₂/NOₓ + contrail-aware routing, on `performance-model`.* Little
new infra; leverages performance + optimizer. *Fit:* named wedge with real willingness-to-pay;
contrail avoidance = ice-supersaturation from the wind/met stack. Highest-leverage-per-line-of-
code capability — it monetizes stuff we already computed.

**`utm-routing`** — *low-altitude profiles via the same interfaces.* eVTOL/drone performance
through `performance-model`'s interface; corridors/geofences through `route-network`. *Fit:* the
un-incumbented edge. *Risk:* proves (or breaks) the generality of the Phase-1 interfaces — if
eVTOL profiles don't fit `performance-model`, that's a design debt surfacing. **This capability
is the acid test for the interface-first bet.**

### Phase 4 — Productization & monetization seams

**`api-service`** — *REST (+ optional gRPC).* *Tech note:* framework choice (FastAPI is the
obvious Python default — async, Pydantic-native, OpenAPI docs for free) lands here, at the edge,
not in the core. *Fit:* primary commercial surface; async + auth + rate-limiting are edge
concerns that must not leak into the engine.

**`navdata-integration`** — *licensed adapters + AIRAC pipeline + entitlement boundary.* The
core monetization seam. Lives outside the Apache core (license section). *Fit:* the payoff of
every "pluggable" decision upstream.

**`cli`** — *Python-native CLI* (Typer/Click/argparse). Adoption & scripting for the open
engine. *Fit:* community-magnet reinforcement; keep it a thin shell over the library.

---

## Where the stack lines up with the strategy — scorecard

| Strategic constraint | How the stack serves it | Where it's at risk |
|---|---|---|
| **1. Community magnet** | Python + PyPI + zero-dep core + optional extras + permissive license + CLI | Heavy transitive deps (GRIB/eccodes, solvers) creeping into the base install |
| **2. Pluggable data boundary** | Adapter interfaces in `route-network`, `performance-model`, `wind-model`, `weather-hazards`; licensed code outside the core | Interface generality unproven until `navdata-integration` & `utm-routing` exercise it |
| **3. No premature productization tax** | Native-core deferred; web framework only at Phase 4; deps by layer | Python perf ceiling at `route-optimizer` could force the native-core decision earlier than planned |
| **4. Credibility by accuracy** | Reference-validated numerics, documented error bounds, pytest, readable pure functions | Every ingestion boundary (winds, hazards, navdata) is a new correctness surface to validate |

**Bottom line:** the stack is coherent with the pitch and roadmap. The through-line — *pure
simple core, dependencies and complexity added by layer, everything proprietary behind an
interface* — is exactly what an open-core, wedge-first strategy needs. The three decisions that
most deserve early, explicit attention because they're hard to reverse:

1. **`flightplan-model` data-model tech** (dataclasses vs. Pydantic) — everything imports it.
2. **The `route-network` adapter interface** — the whole monetization seam rides on it, and
   `utm-routing` will stress-test it.
3. **Keeping `route-optimizer` hot paths isolable** — so the deferred native-core decision stays
   deferrable rather than becoming a rewrite.

---

## Open questions to pressure-test next

- **Data model:** stdlib `dataclasses` + owned JSON schema, or Pydantic/msgspec in the core? (→
  `flightplan-model` design)
- **GRIB library:** cfgrib+xarray vs. pygrib vs. minimal parser — which minimizes install
  friction while staying accurate? (→ `wind-model` design)
- **Solver substrate:** OR-Tools vs. PuLP+CBC vs. SciPy vs. custom — permissive license,
  pip-installable, fast enough? (→ `route-optimizer` design)
- **Native-core trigger:** what profiling threshold flips the Rust/PyO3-core decision, and is the
  API ready to absorb it when it does?
- **Package split:** when (and how) does the Apache core separate from licensed adapter packages
  on PyPI? (→ `navdata-integration` design)
- **LGPL posture:** confirm the OpenAP dynamic-dependency boundary keeps the Apache core clean.
  (→ `performance-model` design)

---

## Sources & references

External facts verified against primary sources on **2026-07-18**; see
[`ecosystem-stack.md`](./ecosystem-stack.md#sources--verification) for the full citation list and
verification notes.

**Internal**
- [`airline-routing-oss-pitch.md`](./airline-routing-oss-pitch.md) — strategy & positioning
- [`ROADMAP.md`](./ROADMAP.md) — capability sequencing
- [`ecosystem-stack.md`](./ecosystem-stack.md) — product/OSS landscape & where Rhumb fits
- [`openspec/changes/geo-primitives/design.md`](../openspec/changes/geo-primitives/design.md) —
  ratified language/units/model decisions
- [`pyproject.toml`](../pyproject.toml) — build backend, license, Python floor, dependency policy
- [`CLAUDE.md`](../CLAUDE.md) — testing/coverage gate and locked-dependency (uv) policy

**External (verified)**
- OpenAP — **LGPL-3.0**: [github.com/TUDelft-CNS-ATM/openap](https://github.com/TUDelft-CNS-ATM/openap)
  (the copyleft boundary the `performance-model` wrapper must respect)
- OpenAIP — **CC BY-NC-SA** (non-commercial): [openaip.net/legal](https://www.openaip.net/legal) ·
  OurAirports — **CC0**: [ourairports.com/data](https://ourairports.com/data/)
- BADA datasets — restricted EUROCONTROL licence; `pyBADA` open: [eurocontrol.int/model/bada](https://www.eurocontrol.int/model/bada)
