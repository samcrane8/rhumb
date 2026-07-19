"""CruiseProfile: the cruise state the optimizer flies each segment at."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class CruiseProfile:
    """The (constant, first-cut) cruise state used to evaluate every segment.

    - ``aircraft_type``: ICAO type designator passed to the performance model.
    - ``mass_kg``: representative cruise mass (constant this cut; see design.md).
    - ``altitude_ft``: cruise altitude.
    - ``tas_kt``: cruise true airspeed in knots.
    """

    aircraft_type: str
    mass_kg: float
    altitude_ft: float
    tas_kt: float

    def __post_init__(self) -> None:
        if self.tas_kt <= 0:
            raise ValueError("tas_kt must be positive")
        if self.mass_kg <= 0:
            raise ValueError("mass_kg must be positive")
