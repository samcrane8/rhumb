"""GriddedWindField: pure-Python trilinear interpolation over a forecast grid.

Dependency-free numerics so the fuel-critical interpolation is auditable and
always tested. The interface is kept so a numpy/vectorized backend can replace
this later without changing callers (see design.md).
"""

from __future__ import annotations

from typing import Sequence

from ..geo import Coordinate
from .base import WindField
from .sample import WindSample

# A 3D field indexed [altitude][latitude][longitude].
Grid3D = Sequence[Sequence[Sequence[float]]]


def _ascending(values: Sequence[float], name: str) -> tuple[float, ...]:
    vals = tuple(float(v) for v in values)
    if len(vals) < 1:
        raise ValueError(f"{name} must have at least one value")
    if any(b <= a for a, b in zip(vals, vals[1:])):
        raise ValueError(f"{name} must be strictly ascending")
    return vals


def _bracket(values: tuple[float, ...], x: float) -> tuple[int, int, float]:
    """Return (i0, i1, frac) bracketing ``x`` in ascending ``values``, clamped.

    Outside the range, clamps to the nearest edge (frac 0, i0 == i1).
    """
    n = len(values)
    if n == 1 or x <= values[0]:
        return 0, 0, 0.0
    if x >= values[-1]:
        return n - 1, n - 1, 0.0
    # values[i] <= x < values[i + 1]
    lo, hi = 0, n - 1
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if values[mid] <= x:
            lo = mid
        else:
            hi = mid
    frac = (x - values[lo]) / (values[hi] - values[lo])
    return lo, hi, frac


def _lerp(a: float, b: float, f: float) -> float:
    return a + (b - a) * f


class GriddedWindField(WindField):
    """Wind field backed by a regular lat/lon/altitude grid.

    Axes must be strictly ascending. ``u``, ``v`` and ``t`` are 3D arrays indexed
    ``[altitude][latitude][longitude]`` in knots, knots, and degrees Celsius.
    Queries outside the grid clamp to the nearest boundary.
    """

    def __init__(
        self,
        latitudes: Sequence[float],
        longitudes: Sequence[float],
        altitudes_ft: Sequence[float],
        u_kt: Grid3D,
        v_kt: Grid3D,
        temperature_c: Grid3D,
    ) -> None:
        self._lats = _ascending(latitudes, "latitudes")
        self._lons = _ascending(longitudes, "longitudes")
        self._alts = _ascending(altitudes_ft, "altitudes_ft")
        shape = (len(self._alts), len(self._lats), len(self._lons))
        for name, arr in (("u_kt", u_kt), ("v_kt", v_kt), ("temperature_c", temperature_c)):
            if (len(arr), len(arr[0]), len(arr[0][0])) != shape:
                raise ValueError(
                    f"{name} shape must be (altitudes, latitudes, longitudes) = {shape}"
                )
        self._u = u_kt
        self._v = v_kt
        self._t = temperature_c

    def _interp(self, arr: Grid3D, iz, iy, ix) -> float:
        (z0, z1, fz), (y0, y1, fy), (x0, x1, fx) = iz, iy, ix
        c00 = _lerp(arr[z0][y0][x0], arr[z0][y0][x1], fx)
        c01 = _lerp(arr[z0][y1][x0], arr[z0][y1][x1], fx)
        c10 = _lerp(arr[z1][y0][x0], arr[z1][y0][x1], fx)
        c11 = _lerp(arr[z1][y1][x0], arr[z1][y1][x1], fx)
        c0 = _lerp(c00, c01, fy)
        c1 = _lerp(c10, c11, fy)
        return _lerp(c0, c1, fz)

    def sample(self, position: Coordinate, altitude_ft: float) -> WindSample:
        iz = _bracket(self._alts, altitude_ft)
        iy = _bracket(self._lats, position.latitude)
        ix = _bracket(self._lons, position.longitude)
        return WindSample(
            u_kt=self._interp(self._u, iz, iy, ix),
            v_kt=self._interp(self._v, iz, iy, ix),
            temperature_c=self._interp(self._t, iz, iy, ix),
        )
