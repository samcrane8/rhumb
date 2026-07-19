"""Decompose a wind sample into track-relative components."""

from __future__ import annotations

import math

from .sample import WindSample


def track_components(sample: WindSample, track_deg: float) -> tuple[float, float]:
    """Along-track and cross-track wind components (knots) for an aircraft track.

    ``track_deg`` is the aircraft's ground track in degrees true. Returns
    ``(along_kt, cross_kt)`` where:

    - ``along_kt`` > 0 is a tailwind (wind blowing along the track), < 0 a headwind.
    - ``cross_kt`` is the perpendicular component (sign: positive from the left).
    """
    theta = math.radians(track_deg)
    sin_t, cos_t = math.sin(theta), math.cos(theta)
    along = sample.u_kt * sin_t + sample.v_kt * cos_t
    cross = sample.u_kt * cos_t - sample.v_kt * sin_t
    return along, cross
