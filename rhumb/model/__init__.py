"""Rhumb flightplan model: the shared route/trajectory vocabulary.

Immutable value types built on :mod:`rhumb.geo` that every routing capability
(`performance-model`, `wind-model`, `route-network`, `route-optimizer`) consumes
and produces. See ``openspec/specs/flightplan-model`` for the contract.
"""

from __future__ import annotations

from ._schema import SCHEMA_VERSION
from .context import FlightContext
from .route import Route
from .trajectory import Trajectory, TrajectoryPoint
from .waypoint import Leg, Waypoint

__all__ = [
    "SCHEMA_VERSION",
    "Waypoint",
    "Leg",
    "Route",
    "TrajectoryPoint",
    "Trajectory",
    "FlightContext",
]
