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

## Status

Early foundations. The first capability, `geo-primitives` (great-circle and rhumb-line
geodesy on WGS-84), is implemented in `rhumb/geo/`.

```bash
python -m venv .venv && .venv/bin/pip install -e ".[dev]"
.venv/bin/python -m pytest
```

```python
from rhumb.geo import Coordinate, great_circle_distance, rhumb_bearing

jfk = Coordinate(40.6398, -73.7789)
lhr = Coordinate(51.4706, -0.4619)
print(great_circle_distance(jfk, lhr).nm)  # ~3000 nm
print(rhumb_bearing(jfk, lhr))             # constant compass bearing, degrees true
```
