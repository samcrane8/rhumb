"""CalmWindField: the dependency-free zero-wind fallback."""

from __future__ import annotations

from ..geo import Coordinate
from .base import WindField
from .isa import isa_temperature_c
from .sample import WindSample


class CalmWindField(WindField):
    """A wind field with no wind anywhere and ISA temperature.

    The fallback used when no forecast is available: zero wind components and the
    standard-atmosphere temperature for the queried altitude. Requires no data.
    """

    def sample(self, position: Coordinate, altitude_ft: float) -> WindSample:
        return WindSample(
            u_kt=0.0,
            v_kt=0.0,
            temperature_c=isa_temperature_c(altitude_ft),
        )
