"""Waypoint and Leg: named positions and the directed segments between them."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Optional

from ..geo import Coordinate, Distance, great_circle_distance, initial_bearing
from ._schema import SCHEMA_VERSION, SCHEMA_VERSION_KEY


@dataclass(frozen=True)
class Waypoint:
    """A position with an optional identifier and optional altitude.

    Wraps a :class:`~rhumb.geo.Coordinate` so validation and geometry live in one
    place. Altitude, when present, is in feet.
    """

    position: Coordinate
    identifier: Optional[str] = None
    altitude_ft: Optional[float] = None

    def to_dict(self) -> dict[str, Any]:
        return {
            SCHEMA_VERSION_KEY: SCHEMA_VERSION,
            "position": [self.position.latitude, self.position.longitude],
            "identifier": self.identifier,
            "altitude_ft": self.altitude_ft,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Waypoint":
        lat, lon = data["position"]
        return cls(
            position=Coordinate(lat, lon),
            identifier=data.get("identifier"),
            altitude_ft=data.get("altitude_ft"),
        )


@dataclass(frozen=True)
class Leg:
    """A directed segment from ``origin`` to ``destination``.

    Geometry is derived on access via ``geo-primitives`` — nothing is stored, so
    there is a single source of truth for distance and bearing.
    """

    origin: Waypoint
    destination: Waypoint

    @property
    def distance(self) -> Distance:
        """Great-circle distance from origin to destination."""
        return great_circle_distance(self.origin.position, self.destination.position)

    @property
    def initial_bearing(self) -> float:
        """Initial great-circle bearing (degrees true) from origin to destination."""
        return initial_bearing(self.origin.position, self.destination.position)

    def to_dict(self) -> dict[str, Any]:
        return {
            SCHEMA_VERSION_KEY: SCHEMA_VERSION,
            "origin": self.origin.to_dict(),
            "destination": self.destination.to_dict(),
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Leg":
        return cls(
            origin=Waypoint.from_dict(data["origin"]),
            destination=Waypoint.from_dict(data["destination"]),
        )
