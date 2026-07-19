"""WindSample: wind components and temperature at a point."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class WindSample:
    """Wind and temperature at a single location.

    - ``u_kt``: eastward wind component in knots (positive = blowing toward east).
    - ``v_kt``: northward wind component in knots (positive = blowing toward north).
    - ``temperature_c``: temperature in degrees Celsius.
    """

    u_kt: float
    v_kt: float
    temperature_c: float
