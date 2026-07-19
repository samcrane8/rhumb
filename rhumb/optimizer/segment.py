"""Per-segment evaluation under wind and performance."""

from __future__ import annotations

from dataclasses import dataclass

from ..geo import Distance, great_circle_distance, initial_bearing, intermediate_point
from ..navdata import Fix
from ..performance import PerformanceModel, PerformanceState
from ..wind import WindField, track_components
from .profile import CruiseProfile

# Ground speed floor (kt): keeps time finite/positive under an extreme modelled
# headwind stronger than the cruise true airspeed.
_MIN_GROUND_SPEED_KT = 1.0


@dataclass(frozen=True)
class SegmentMetrics:
    """Cost metrics for one flown segment."""

    distance: Distance
    ground_speed_kt: float
    time_s: float
    fuel_kg: float


def evaluate_segment(
    origin: Fix,
    destination: Fix,
    wind: WindField,
    performance: PerformanceModel,
    profile: CruiseProfile,
) -> SegmentMetrics:
    """Ground speed, time, and fuel for flying ``origin`` -> ``destination``.

    Wind is sampled at the segment midpoint on the initial great-circle bearing;
    the along-track component adjusts true airspeed to ground speed.
    """
    a, b = origin.position, destination.position
    distance = great_circle_distance(a, b)
    bearing = initial_bearing(a, b)
    midpoint = intermediate_point(a, b, 0.5)

    sample = wind.sample(midpoint, profile.altitude_ft)
    along_kt, _cross = track_components(sample, bearing)
    ground_speed = max(profile.tas_kt + along_kt, _MIN_GROUND_SPEED_KT)

    time_s = distance.nm / ground_speed * 3600.0

    state = PerformanceState(
        mass_kg=profile.mass_kg,
        altitude_ft=profile.altitude_ft,
        tas_kt=profile.tas_kt,
    )
    fuel_kg = performance.fuel_flow(profile.aircraft_type, state) * time_s

    return SegmentMetrics(
        distance=distance,
        ground_speed_kt=ground_speed,
        time_s=time_s,
        fuel_kg=fuel_kg,
    )
