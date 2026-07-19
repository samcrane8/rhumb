"""The :class:`Distance` value type.

Distances are stored internally in metres and exposed through explicit unit
accessors so call sites never have to guess the unit. The aviation-default view
is nautical miles (:attr:`Distance.nm`).
"""

from __future__ import annotations

from dataclasses import dataclass

from .constants import METERS_PER_KILOMETER, METERS_PER_NAUTICAL_MILE


@dataclass(frozen=True, order=True)
class Distance:
    """An immutable distance, stored in metres with explicit unit accessors."""

    meters: float

    @classmethod
    def from_nm(cls, nautical_miles: float) -> "Distance":
        return cls(nautical_miles * METERS_PER_NAUTICAL_MILE)

    @classmethod
    def from_km(cls, kilometers: float) -> "Distance":
        return cls(kilometers * METERS_PER_KILOMETER)

    @property
    def m(self) -> float:
        """Distance in metres."""
        return self.meters

    @property
    def km(self) -> float:
        """Distance in kilometres."""
        return self.meters / METERS_PER_KILOMETER

    @property
    def nm(self) -> float:
        """Distance in nautical miles (aviation default)."""
        return self.meters / METERS_PER_NAUTICAL_MILE

    def __repr__(self) -> str:  # pragma: no cover - cosmetic
        return f"Distance({self.nm:.3f} nm)"
