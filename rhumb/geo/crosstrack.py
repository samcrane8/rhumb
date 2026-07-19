"""Cross-track and along-track distance of a point relative to a great-circle path."""

from __future__ import annotations

import math

from .constants import EARTH_RADIUS_M
from .coordinate import Coordinate
from .distance import Distance
from .greatcircle import _central_angle, initial_bearing


def cross_track_distance(
    point: Coordinate, start: Coordinate, end: Coordinate
) -> Distance:
    """Signed perpendicular distance of ``point`` from the ``start``->``end`` path.

    The sign indicates which side of the path the point lies on: positive to the
    right of the start->end direction, negative to the left. A point on the path
    returns approximately zero.
    """
    delta13 = _central_angle(start, point)
    theta13 = math.radians(initial_bearing(start, point))
    theta12 = math.radians(initial_bearing(start, end))
    sin_xt = math.sin(delta13) * math.sin(theta13 - theta12)
    delta_xt = math.asin(max(-1.0, min(1.0, sin_xt)))
    return Distance(delta_xt * EARTH_RADIUS_M)


def along_track_distance(
    point: Coordinate, start: Coordinate, end: Coordinate
) -> Distance:
    """Distance from ``start`` to the point on the path closest to ``point``.

    Measured along the ``start``->``end`` great circle.
    """
    delta13 = _central_angle(start, point)
    theta13 = math.radians(initial_bearing(start, point))
    theta12 = math.radians(initial_bearing(start, end))
    delta_xt = math.asin(
        max(-1.0, min(1.0, math.sin(delta13) * math.sin(theta13 - theta12)))
    )
    ratio = math.cos(delta13) / math.cos(delta_xt)
    delta_at = math.acos(max(-1.0, min(1.0, ratio)))
    # Sign the along-track distance by the direction of travel along the path.
    signed = math.copysign(delta_at, math.cos(theta13 - theta12))
    return Distance(signed * EARTH_RADIUS_M)
