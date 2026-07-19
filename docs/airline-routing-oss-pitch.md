# Open-Source Flight Planning — Opportunity Memo

*Category: Airline "routing" / operational flight planning · Draft v1 · July 2026*

---

## One-line thesis

The airline flight-planning market is a certified, navdata-gated oligopoly (Jeppesen, Lufthansa Systems, Sabre, NAVBLUE) with essentially **no open-source operational alternative**. An **open-core** play — open the optimization + performance engine, monetize navdata integration, certification, and hosted APIs — can win the un-incumbented edge (drones/UTM, eVTOL, sustainability analytics, small operators) before moving upmarket.

---

## What "routing" actually means

"Airline routing" spans three distinct layers, each a different market:

| Layer | What it decides | Nature |
|---|---|---|
| **1. Operational flight planning** | The fuel-optimal 4D trajectory for a single flight (airways/free-route, winds, fuel load, legal dispatch release) | Safety- & revenue-critical; most mature software market |
| **2. Network & schedule planning** | Which city pairs to fly, how often, with which fleet | Strategic optimization over demand & profitability |
| **3. Resource routing / rotations** | Assigning tail numbers (aircraft routing) and crews (pairing/rostering) to the schedule | Large-scale integer optimization |

Most people saying "airline routing" mean **Layer 1**. That's the primary target; Layers 2–3 are adjacent expansion.

---

## State of the market

The commercial flight-planning market is **consolidated and growing steadily**: ~$0.73B (2023) → ~$1.29B (2031) at ~7.3% CAGR. The same handful of names own nearly everything, and switching is rare because these systems are certified, integrated into ops control, and safety-regulated.

### Top products by layer

**Layer 1 — Operational flight planning**

- **Jeppesen (Boeing)** — incumbent giant; *also* the dominant navigation-data provider (this matters — see moats).
- **Lido / Flight 4D (Lufthansa Systems)** — main rival for large carriers; *also* a navdata provider.
- **FlightKeys (5D)** — the modern insurgent. Single-pass, gate-to-gate trajectory optimization using real airframe/engine polars instead of lookup tables. Claims ~100 customers / ~10,000 aircraft. The one actually taking share recently.
- **NAVBLUE / N-Flight Planning (Airbus)** — the Airbus-side equivalent.
- **AIR SUPPORT (PPS)**, **ForeFlight (Boeing)**, **Universal** — strong in business aviation / smaller operators.

**Layer 2 — Network & schedule planning**

- **Sabre** ("Sabre Mosaic," formerly AirVision) — entrenched leader. IBS Software and others present.

**Layer 3 — Crew & tail-assignment optimization**

- **Jeppesen** (former Carmen / GE Digital optimization engines) and **Sabre** dominate; Lufthansa Systems and IBS in the mix.

**Through-line:** Jeppesen/Boeing, Lufthansa Systems, Sabre, Amadeus, and NAVBLUE own the stack top to bottom.

---

## Open-source landscape — what already exists

There *are* open-source projects, but almost entirely in the **research/academic** layer, not operational dispatch:

- **OpenAP** (TU Delft — Junzi Sun; LGPL-3.0) — the most serious. An open aircraft-performance model + Python toolkit (thrust, drag, fuel burn, emissions, kinematics). Explicitly a research alternative to **BADA**, EUROCONTROL's licensed performance model that underpins most commercial tools.
- **OpenAP.top** — companion doing open flight-trajectory optimization (wind-/fuel-/cost-optimal single trajectories). The closest open thing to Layer-1 routing, but built for sustainability/ATM research, **not certified dispatch**.
- **`traffic` library + OpenSky Network** — open trajectory data/analysis tooling. Adjacent, not planning.
- **GitHub "flight-planning" topic** — otherwise hobbyist/GA/flight-sim projects (glider planners, VFR METAR tools, sim APIs) and toy network-planning demos; single-digit stars, none production-grade.

**Bottom line:** an emerging open aviation-performance and trajectory-research stack exists (OpenAP is the anchor), but **there is no open-source operational flight-planning system** an airline could dispatch on.

---

## Is there space? — Openings vs. moats

### The genuine openings

- **The performance-model layer is already being disrupted openly.** OpenAP proves a credible BADA alternative is buildable. Extending it into a well-engineered open **route optimizer** (winds + airways + free-route + cost index) is technically feasible and demanded by research, consultancies, new entrants, and small operators priced out of Jeppesen.
- **Network & rotation optimization are, at core, OR problems** (column generation, MILP). Open solvers exist; the algorithms are published. An open reference implementation would have real academic and low-end-carrier pull.
- **Lock-in fatigue + a greenfield edge.** Drones/UTM and eVTOL have *no* entrenched incumbent and want open, API-first tooling.

### The walls that keep it empty

- **Navdata is the real moat — not the algorithm.** Operational planning needs current AIRAC-cycle aeronautical data (airways, waypoints, restrictions, procedures), licensed almost entirely by **Jeppesen and Lido** — *the incumbents are the data vendors*. Open sources (OpenAIP, public AIPs) are incomplete and not certifiable. An OSS planner still licenses the expensive part from a competitor.
- **Certification & liability.** A dispatch release is a legal document; fuel-planning errors kill people. Airlines buy accountable vendors, not un-warrantied repos.
- **It's a services sale, not a download.** Ops-control integration, SLAs, 24/7 support, weather feeds — why even FlightKeys sells as a full commercial product, not open core.

---

## Recommended play

**Not** "open-source Jeppesen" (navdata + liability walls make a pure-OSS play weak). Instead, **open core**:

1. **Open the engine** — the trajectory/route optimizer + performance stack, built on/around OpenAP. This is the credible moat-eroder and the community magnet.
2. **Monetize the un-fun parts** — navdata integration & licensing, certification, support, and a hosted/managed API.
3. **Wedge on the un-incumbented edge** — drones/UTM, eVTOL, sustainability analytics, and small operators — *not* a frontal assault on Jeppesen's airline accounts.
4. **Expand upmarket later** — from analytics/advisory into certified dispatch as trust and data coverage compound.

**Fit with the "unsexy SaaS" thesis:** strong. Boring, mission-critical, oligopoly-priced, and lock-in-resented — with a real open-source seam that no incumbent wants to open themselves.

### Open risks to pressure-test next

- Can enough navdata be assembled openly/cheaply to be *useful* (even if not certifiable) for the wedge segments?
- Is the drone/UTM/eVTOL segment large and willing-to-pay *now*, or still too early?
- Does an open engine actually erode incumbent moats, or do buyers only ever care about the data + liability (in which case "open" buys little)?

---

## Name — Rhumb (working)

A **rhumb line** is a path of constant compass bearing — a core navigation term, on-theme for a routing engine. Pronounced "rum" (silent h/b); a tagline like *"constant-bearing flight routing"* doubles as an explainer and pronunciation cue.

**Why it clears the bar:** the namespace that matters is open — no open-source routing project, flight-planning tool, or AI product is named Rhumb, and the `rhumb` PyPI/GitHub name appears free. Contrast the discarded `openroute`, which collided head-on with **openrouteservice** (the dominant OSS route planner) and phonetically with **OpenRouter** (the hot LLM gateway).

**Existing "Rhumb" uses — all in unrelated lanes:** Rhumb Studio (design, `rhumb.co`), Rhumbix (construction tech), RhumbLine Advisers (finance). None in aviation or dev tooling.

**To-do before committing spend:**
- USPTO trademark search in the software class (look closest at Rhumb Studio).
- Domain: `rhumb.com`/`.co` likely taken — plan a modifier (`rhumb.dev`, `flyrhumb.com`, on-theme `rhumb.aero`).
- Claim the `rhumb` PyPI package + GitHub org early to lock the namespace.

---

## Sources

- [Lido Flight 4D — Lufthansa Systems](https://www.lhsystems.com/solutions/operations-control-center/lido-flight-4d)
- [FlightKeys](https://www.flightkeys.com/)
- [N-Flight Planning — NAVBLUE](https://www.navblue.aero/product/n-flight-planning/)
- [Flight Planning Software Market to $1.29B by 2031 — The Insight Partners](https://www.prnewswire.co.uk/news-releases/flight-planning-software-market-skyrockets-to-1-29-billion-by-2031-dominated-by-tech-giants---amadeus-it-group-sa-collins-aerospace-and-cae-inc--the-insight-partners-302319568.html)
- [Sabre Network Planning & Optimization](https://www.sabre.com/products/suites/network-planning-and-optimization/)
- [Jeppesen Crew Pairing](https://ww2.jeppesen.com/airline-crew-optimization-solutions/airline-crew-pairing/) · [Tail Assignment](https://ww2.jeppesen.com/network-and-operations-management/tail-assignment/)
- [OpenAP (GitHub, TU Delft)](https://github.com/junzis/openap) · [OpenAP.top trajectory optimization paper](https://www.mdpi.com/2226-4310/9/7/383)
- [Jeppesen NavData](https://ww2.jeppesen.com/navigation-solutions/navdata/)
