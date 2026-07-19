"""Trajectory: a time- and altitude-stamped 4D path."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Any

from ..geo import Coordinate
from ._schema import SCHEMA_VERSION, SCHEMA_VERSION_KEY


@dataclass(frozen=True)
class TrajectoryPoint:
    """A single 4D state: position, altitude (feet), and a UTC timestamp.

    The timestamp must be timezone-aware; a naive datetime is rejected to avoid
    silent local/UTC ambiguity along a trajectory.
    """

    position: Coordinate
    altitude_ft: float
    time: datetime

    def __post_init__(self) -> None:
        if self.time.tzinfo is None or self.time.utcoffset() is None:
            raise ValueError("trajectory point time must be timezone-aware (UTC)")

    def to_dict(self) -> dict[str, Any]:
        return {
            SCHEMA_VERSION_KEY: SCHEMA_VERSION,
            "position": [self.position.latitude, self.position.longitude],
            "altitude_ft": self.altitude_ft,
            "time": self.time.isoformat(),
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "TrajectoryPoint":
        lat, lon = data["position"]
        return cls(
            position=Coordinate(lat, lon),
            altitude_ft=data["altitude_ft"],
            time=datetime.fromisoformat(data["time"]),
        )


@dataclass(frozen=True)
class Trajectory:
    """An ordered sequence of :class:`TrajectoryPoint`."""

    points: tuple[TrajectoryPoint, ...]

    def __init__(self, points) -> None:
        object.__setattr__(self, "points", tuple(points))

    def to_dict(self) -> dict[str, Any]:
        return {
            SCHEMA_VERSION_KEY: SCHEMA_VERSION,
            "points": [p.to_dict() for p in self.points],
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Trajectory":
        return cls(TrajectoryPoint.from_dict(p) for p in data["points"])
