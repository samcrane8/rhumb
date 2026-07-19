"""Rhumb geodesy primitives: great-circle and rhumb-line math on WGS-84.

Pure, dependency-light functions that every later Rhumb capability builds on.
See ``openspec/specs/geo-primitives`` for the behavioural contract.
"""

from __future__ import annotations

from .constants import (
    EARTH_RADIUS_M,
    EARTH_RADIUS_NM,
    METERS_PER_KILOMETER,
    METERS_PER_NAUTICAL_MILE,
)
from .coordinate import Coordinate
from .crosstrack import along_track_distance, cross_track_distance
from .distance import Distance
from .greatcircle import (
    destination_point,
    final_bearing,
    great_circle_distance,
    initial_bearing,
    intermediate_point,
)
from .rhumbline import rhumb_bearing, rhumb_distance

__all__ = [
    "Coordinate",
    "Distance",
    "EARTH_RADIUS_M",
    "EARTH_RADIUS_NM",
    "METERS_PER_KILOMETER",
    "METERS_PER_NAUTICAL_MILE",
    "great_circle_distance",
    "initial_bearing",
    "final_bearing",
    "intermediate_point",
    "destination_point",
    "rhumb_distance",
    "rhumb_bearing",
    "cross_track_distance",
    "along_track_distance",
]
