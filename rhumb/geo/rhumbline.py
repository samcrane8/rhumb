"""Rhumb-line (loxodrome) geodesy: constant-bearing distance and bearing.

A rhumb line crosses every meridian at the same angle — a path of constant
compass bearing, the navigation concept Rhumb is named for.
"""

from __future__ import annotations

import math

from .constants import EARTH_RADIUS_M
from .coordinate import Coordinate
from .distance import Distance

# Below this change in "stretched" latitude the meridional parts are treated as
# an east-west (constant-latitude) rhumb line.
_MERIDIONAL_EPS = 1e-12


def _delta_psi(phi1: float, phi2: float) -> float:
    """Difference in stretched (Mercator) latitude between two latitudes (radians)."""
    return math.log(
        math.tan(math.pi / 4.0 + phi2 / 2.0) / math.tan(math.pi / 4.0 + phi1 / 2.0)
    )


def _rhumb_components(a: Coordinate, b: Coordinate) -> tuple[float, float, float]:
    """Return ``(dphi, dpsi, dlambda)`` in radians, with dlambda taking the short way."""
    phi1 = math.radians(a.latitude)
    phi2 = math.radians(b.latitude)
    dphi = phi2 - phi1
    dlambda = math.radians(b.longitude - a.longitude)
    # Take the shorter route across the antimeridian.
    if abs(dlambda) > math.pi:
        dlambda -= math.copysign(2.0 * math.pi, dlambda)
    dpsi = _delta_psi(phi1, phi2)
    return dphi, dpsi, dlambda


def rhumb_distance(a: Coordinate, b: Coordinate) -> Distance:
    """Distance along the rhumb (constant-bearing) line from ``a`` to ``b``."""
    dphi, dpsi, dlambda = _rhumb_components(a, b)
    # q is the ratio dphi/dpsi; near an east-west track dpsi -> 0, so fall back
    # to cos(latitude) to keep the constant-latitude case well defined.
    if abs(dpsi) > _MERIDIONAL_EPS:
        q = dphi / dpsi
    else:
        q = math.cos(math.radians(a.latitude))
    dist = math.hypot(dphi, q * dlambda) * EARTH_RADIUS_M
    return Distance(dist)


def rhumb_bearing(a: Coordinate, b: Coordinate) -> float:
    """Constant bearing (degrees true, [0, 360)) of the rhumb line from ``a`` to ``b``."""
    _, dpsi, dlambda = _rhumb_components(a, b)
    return math.degrees(math.atan2(dlambda, dpsi)) % 360.0
