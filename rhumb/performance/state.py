"""PerformanceState: the point-query input for a performance model."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class PerformanceState:
    """An aircraft's instantaneous state for a performance query.

    Speed may be given as either a Mach number or a true airspeed in knots;
    exactly one must be supplied. Backends read whichever is provided.
    """

    mass_kg: float
    altitude_ft: float
    mach: Optional[float] = None
    tas_kt: Optional[float] = None

    def __post_init__(self) -> None:
        if self.mass_kg <= 0:
            raise ValueError("mass_kg must be positive")
        if self.altitude_ft < 0:
            raise ValueError("altitude_ft must be non-negative")
        if (self.mach is None) == (self.tas_kt is None):
            raise ValueError("provide exactly one of mach or tas_kt")
        if self.mach is not None and self.mach <= 0:
            raise ValueError("mach must be positive")
        if self.tas_kt is not None and self.tas_kt <= 0:
            raise ValueError("tas_kt must be positive")
