"""Great-circle geodesy: distance, bearing, interpolation, destination point."""

from __future__ import annotations

import math

from .constants import EARTH_RADIUS_M
from .coordinate import Coordinate
from .distance import Distance


def _norm_bearing_deg(bearing_deg: float) -> float:
    """Normalise a bearing to degrees true in [0, 360)."""
    return bearing_deg % 360.0


def _norm_lon_rad(dlon_rad: float) -> float:
    """Normalise a longitude difference (radians) to [-pi, pi]."""
    return (dlon_rad + math.pi) % (2.0 * math.pi) - math.pi


def _central_angle(a: Coordinate, b: Coordinate) -> float:
    """Great-circle central angle (radians) between two coordinates (haversine)."""
    phi1 = math.radians(a.latitude)
    phi2 = math.radians(b.latitude)
    dphi = math.radians(b.latitude - a.latitude)
    dlambda = math.radians(b.longitude - a.longitude)
    h = (
        math.sin(dphi / 2.0) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2.0) ** 2
    )
    return 2.0 * math.atan2(math.sqrt(h), math.sqrt(1.0 - h))


def great_circle_distance(a: Coordinate, b: Coordinate) -> Distance:
    """Shortest (great-circle) distance between two coordinates."""
    return Distance(_central_angle(a, b) * EARTH_RADIUS_M)


def initial_bearing(a: Coordinate, b: Coordinate) -> float:
    """Initial bearing of the great-circle path from ``a`` to ``b``.

    Returns degrees true in [0, 360). Undefined when ``a`` and ``b`` coincide;
    returns 0.0 in that degenerate case.
    """
    phi1 = math.radians(a.latitude)
    phi2 = math.radians(b.latitude)
    dlambda = math.radians(b.longitude - a.longitude)
    y = math.sin(dlambda) * math.cos(phi2)
    x = math.cos(phi1) * math.sin(phi2) - math.sin(phi1) * math.cos(phi2) * math.cos(
        dlambda
    )
    if x == 0.0 and y == 0.0:
        return 0.0
    return _norm_bearing_deg(math.degrees(math.atan2(y, x)))


def final_bearing(a: Coordinate, b: Coordinate) -> float:
    """Bearing at which the great-circle path from ``a`` arrives at ``b``."""
    return _norm_bearing_deg(initial_bearing(b, a) + 180.0)


def intermediate_point(a: Coordinate, b: Coordinate, fraction: float) -> Coordinate:
    """Point at ``fraction`` of the great-circle path from ``a`` to ``b``.

    ``fraction`` 0.0 returns ``a`` and 1.0 returns ``b``.
    """
    delta = _central_angle(a, b)
    if delta == 0.0:
        return a

    phi1 = math.radians(a.latitude)
    phi2 = math.radians(b.latitude)
    lambda1 = math.radians(a.longitude)
    lambda2 = math.radians(b.longitude)

    sin_delta = math.sin(delta)
    A = math.sin((1.0 - fraction) * delta) / sin_delta
    B = math.sin(fraction * delta) / sin_delta

    x = A * math.cos(phi1) * math.cos(lambda1) + B * math.cos(phi2) * math.cos(lambda2)
    y = A * math.cos(phi1) * math.sin(lambda1) + B * math.cos(phi2) * math.sin(lambda2)
    z = A * math.sin(phi1) + B * math.sin(phi2)

    phi = math.atan2(z, math.sqrt(x * x + y * y))
    lam = math.atan2(y, x)
    return Coordinate(math.degrees(phi), math.degrees(_norm_lon_rad(lam)))


def destination_point(
    start: Coordinate, bearing_deg: float, distance: Distance
) -> Coordinate:
    """Destination reached from ``start`` travelling ``distance`` on ``bearing_deg``."""
    delta = distance.m / EARTH_RADIUS_M
    theta = math.radians(bearing_deg)
    phi1 = math.radians(start.latitude)
    lambda1 = math.radians(start.longitude)

    sin_phi2 = math.sin(phi1) * math.cos(delta) + math.cos(phi1) * math.sin(
        delta
    ) * math.cos(theta)
    phi2 = math.asin(max(-1.0, min(1.0, sin_phi2)))
    lambda2 = lambda1 + math.atan2(
        math.sin(theta) * math.sin(delta) * math.cos(phi1),
        math.cos(delta) - math.sin(phi1) * sin_phi2,
    )
    return Coordinate(math.degrees(phi2), math.degrees(_norm_lon_rad(lambda2)))
