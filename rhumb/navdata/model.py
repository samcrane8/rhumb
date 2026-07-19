"""Navdata model types: Fix, Airway, FreeRouteRegion."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from ..geo import Coordinate


class FixKind(Enum):
    """The kind of a navigation fix."""

    WAYPOINT = "waypoint"
    NAVAID = "navaid"
    AIRPORT = "airport"


@dataclass(frozen=True)
class Fix:
    """A navigation fix: a uniquely-identified position of a given kind.

    A navdata entity, distinct from ``flightplan-model``'s plan-level ``Waypoint``.
    """

    identifier: str
    position: Coordinate
    kind: FixKind = FixKind.WAYPOINT


@dataclass(frozen=True)
class Airway:
    """A named airway as an ordered sequence of two or more fix identifiers."""

    name: str
    fixes: tuple[str, ...]

    def __init__(self, name: str, fixes) -> None:
        ids = tuple(fixes)
        if len(ids) < 2:
            raise ValueError("an airway requires at least two fixes")
        object.__setattr__(self, "name", name)
        object.__setattr__(self, "fixes", ids)


@dataclass(frozen=True)
class FreeRouteRegion:
    """A region within which every pair of member fixes is directly connectable."""

    name: str
    members: frozenset[str]

    def __init__(self, name: str, members) -> None:
        object.__setattr__(self, "name", name)
        object.__setattr__(self, "members", frozenset(members))
