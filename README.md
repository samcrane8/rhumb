# Rhumb

Open-core flight-routing and operational flight-planning engine.

> A **rhumb line** is a path of constant compass bearing — a core navigation concept, and
> the namesake of this project. Pronounced "rum".

Rhumb is an open engine for Layer-1 operational flight planning: **wind/fuel/cost-optimal 4D
trajectories**, built on and around the open aviation-performance stack. See
[`docs/airline-routing-oss-pitch.md`](docs/airline-routing-oss-pitch.md) for the thesis,
[`docs/ROADMAP.md`](docs/ROADMAP.md) for the capability roadmap,
[`docs/tech-stack-analysis.md`](docs/tech-stack-analysis.md) for the stack rationale, and
[`docs/licensing.md`](docs/licensing.md) for the licence posture.

## Status

**Phase 1 complete — the engine computes optimal routes end to end.** Six capabilities are
shipped, each spec-driven (see [`openspec/specs/`](openspec/specs/)):

| Capability | Package | What it does |
|---|---|---|
| `geo-primitives` | `rhumb.geo` | Great-circle & rhumb-line geodesy on WGS-84 (distance, bearing, interpolation, cross-track) |
| `flightplan-model` | `rhumb.model` | Waypoint / route / 4D-trajectory data model with stable JSON serialization |
| `performance-model` | `rhumb.performance` | Aircraft fuel flow, thrust, drag, emissions — OpenAP-backed, behind a swappable interface |
| `wind-model` | `rhumb.wind` | Wind/temperature fields: ISA atmosphere, gridded interpolation, GRIB2 ingestion, track-relative components |
| `route-network` | `rhumb.navdata` | Pluggable airway/free-route navigation graph with first-class provenance & AIRAC validity |
| `route-optimizer` | `rhumb.optimizer` | Minimum-cost lateral routing under wind + performance, emitting a 4D trajectory |

The core installs with **zero runtime dependencies**; heavy/optional backends are extras
(`rhumb[performance]`, `rhumb[wind]`).

## Install

```bash
pip install rhumb                 # core engine, zero dependencies
pip install "rhumb[performance]"  # + OpenAP aircraft performance
pip install "rhumb[wind]"         # + GRIB2 wind ingestion (cfgrib/xarray, needs eccodes)
```

## Example — optimize a route

```python
from rhumb.geo import Coordinate
from rhumb.navdata import Fix, Airway, RouteNetwork
from rhumb.wind import CalmWindField
from rhumb.performance import OpenApPerformanceModel   # needs rhumb[performance]
from rhumb.optimizer import CruiseProfile, optimize_route, min_cost

network = RouteNetwork(
    [Fix("EGLL", Coordinate(51.47, -0.46)),
     Fix("DOGAL", Coordinate(54.0, -15.0)),
     Fix("KJFK", Coordinate(40.64, -73.78))],
    [Airway("NATZ", ["EGLL", "DOGAL", "KJFK"])],
)
profile = CruiseProfile(aircraft_type="A320", mass_kg=65000, altitude_ft=37000, tas_kt=450)

route = optimize_route(
    network, "EGLL", "KJFK",
    wind=CalmWindField(),
    performance=OpenApPerformanceModel(),
    profile=profile,
    objective=min_cost(cost_index=30),
)
print(" -> ".join(f.identifier for f in route.fixes))  # EGLL -> DOGAL -> KJFK
print(f"{route.total_time_s / 3600:.1f} h, {route.total_fuel_kg / 1000:.1f} t")  # ~6.7 h, ~17.5 t
```

The optimizer depends only on the wind/performance *interfaces*, so any backend can be injected
— `CalmWindField` and a stub performance model keep it fully runnable without the extras.

## Example — geodesy (zero dependencies)

```python
from rhumb.geo import Coordinate, great_circle_distance, rhumb_bearing

jfk = Coordinate(40.6398, -73.7789)
lhr = Coordinate(51.4706, -0.4619)
print(great_circle_distance(jfk, lhr).nm)  # ~3000 nm
print(rhumb_bearing(jfk, lhr))             # constant compass bearing, degrees true
```

## Development

Feature development is **spec-driven** via [OpenSpec](https://openspec.dev). See
[`CLAUDE.md`](CLAUDE.md) for the workflow. Nothing non-trivial gets built without a reviewed
change proposal and spec first.

Dependencies and the Python version are **locked** with [uv](https://docs.astral.sh/uv/): the
supported range is declared in `pyproject.toml` (`requires-python`), the dev interpreter is
pinned in `.python-version`, and exact package versions are pinned in `uv.lock`.

```bash
uv sync                          # create the locked env (installs the dev group)
uv run pytest                    # tests + coverage gate (fails < 90%)
uv run --extra performance pytest  # also run the OpenAP-backed tests
uv run --extra wind pytest         # also run the GRIB2 ingestion tests
```

Tests mirror every spec scenario, and CI enforces the ≥90% coverage gate across Python
3.11–3.14. Add or change a dependency with `uv add <pkg>` / `uv add --group dev <pkg>` (never
hand-edit `uv.lock`), then commit the updated `pyproject.toml` **and** `uv.lock` together.

## Licence

Apache-2.0 (see [`docs/licensing.md`](docs/licensing.md) for the dependency/data licence posture;
a root `LICENSE` file is pending).
