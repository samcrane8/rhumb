# Rhumb

Open-core flight-routing and operational flight-planning engine.

> A **rhumb line** is a path of constant compass bearing — a core navigation concept, and
> the namesake of this project. Pronounced "rum".

Rhumb is building an open engine for Layer-1 operational flight planning: wind/fuel/cost-optimal
4D trajectories, built on and around the open aviation-performance stack. See
[`docs/airline-routing-oss-pitch.md`](docs/airline-routing-oss-pitch.md) for the thesis and
[`docs/ROADMAP.md`](docs/ROADMAP.md) for the capability roadmap.

## Development

Feature development is **spec-driven** via [OpenSpec](https://openspec.dev). See
[`CLAUDE.md`](CLAUDE.md) for the workflow. Nothing non-trivial gets built without a reviewed
change proposal and spec first.

Dependencies and the Python version are **locked** with [uv](https://docs.astral.sh/uv/): the
supported range is declared in `pyproject.toml` (`requires-python`), the dev interpreter is
pinned in `.python-version`, and exact package versions are pinned in `uv.lock`.

```bash
uv sync              # create the locked env (installs the dev group)
uv run pytest        # tests + coverage gate (fails < 90%)
```

Add or change a dependency with `uv add <pkg>` / `uv add --group dev <pkg>` (never hand-edit
`uv.lock`), then commit the updated `pyproject.toml` **and** `uv.lock` together.

## Status

Early foundations. The first capability, `geo-primitives` (great-circle and rhumb-line
geodesy on WGS-84), is implemented in `rhumb/geo/`.

```python
from rhumb.geo import Coordinate, great_circle_distance, rhumb_bearing

jfk = Coordinate(40.6398, -73.7789)
lhr = Coordinate(51.4706, -0.4619)
print(great_circle_distance(jfk, lhr).nm)  # ~3000 nm
print(rhumb_bearing(jfk, lhr))             # constant compass bearing, degrees true
```
