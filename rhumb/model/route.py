"""Route: an ordered sequence of waypoints and the legs between them."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from ..geo import Distance
from ._schema import SCHEMA_VERSION, SCHEMA_VERSION_KEY
from .waypoint import Leg, Waypoint


@dataclass(frozen=True)
class Route:
    """An ordered path of two or more waypoints.

    A route with fewer than two waypoints is rejected at construction — there is
    no leg to fly.
    """

    waypoints: tuple[Waypoint, ...]

    def __init__(self, waypoints) -> None:
        wps = tuple(waypoints)
        if len(wps) < 2:
            raise ValueError("a route requires at least two waypoints")
        object.__setattr__(self, "waypoints", wps)

    @property
    def legs(self) -> tuple[Leg, ...]:
        """The ordered legs between consecutive waypoints."""
        return tuple(
            Leg(a, b) for a, b in zip(self.waypoints, self.waypoints[1:])
        )

    @property
    def total_distance(self) -> Distance:
        """Total great-circle distance along the route."""
        return Distance(sum(leg.distance.m for leg in self.legs))

    def to_dict(self) -> dict[str, Any]:
        return {
            SCHEMA_VERSION_KEY: SCHEMA_VERSION,
            "waypoints": [wp.to_dict() for wp in self.waypoints],
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Route":
        return cls(Waypoint.from_dict(wp) for wp in data["waypoints"])
