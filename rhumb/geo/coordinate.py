"""The :class:`Coordinate` value type: latitude/longitude on the WGS-84 datum."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Coordinate:
    """A geographic point in decimal degrees on the WGS-84 datum.

    Convention: ``(latitude, longitude)``. Latitude must lie in [-90, 90] and
    longitude in [-180, 180]; out-of-range values raise :class:`ValueError` at
    construction so a transposed or malformed coordinate can never flow
    downstream.
    """

    latitude: float
    longitude: float

    def __post_init__(self) -> None:
        if not -90.0 <= self.latitude <= 90.0:
            raise ValueError(
                f"latitude {self.latitude} out of range [-90, 90]"
            )
        if not -180.0 <= self.longitude <= 180.0:
            raise ValueError(
                f"longitude {self.longitude} out of range [-180, 180]"
            )

    def __repr__(self) -> str:  # pragma: no cover - cosmetic
        return f"Coordinate(lat={self.latitude}, lon={self.longitude})"
