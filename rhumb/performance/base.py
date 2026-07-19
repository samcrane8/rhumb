"""The backend-agnostic performance-model interface and result types."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import Enum

from .state import PerformanceState


class Phase(Enum):
    """Flight phase for a per-segment estimate."""

    CLIMB = "climb"
    CRUISE = "cruise"
    DESCENT = "descent"


@dataclass(frozen=True)
class PerformancePoint:
    """Performance values at a single state.

    - ``fuel_flow_kgs``: fuel flow in kilograms per second.
    - ``thrust_n``: net thrust in newtons.
    - ``drag_n``: drag in newtons.
    """

    fuel_flow_kgs: float
    thrust_n: float
    drag_n: float


@dataclass(frozen=True)
class PhaseEstimate:
    """Fuel and time for a flight-phase segment."""

    fuel_kg: float
    time_s: float


class UnknownAircraftError(ValueError):
    """Raised when a performance model is queried with an unsupported aircraft type."""

    def __init__(self, aircraft_type: str) -> None:
        super().__init__(f"unsupported aircraft type: {aircraft_type!r}")
        self.aircraft_type = aircraft_type


class PerformanceModel(ABC):
    """Interface every performance backend implements.

    Consumers depend on this abstraction, not on any particular backend
    (OpenAP, a licensed BADA model, or a test double).
    """

    @abstractmethod
    def supported_aircraft(self) -> frozenset[str]:
        """The set of aircraft type identifiers this backend supports."""

    @abstractmethod
    def performance(
        self, aircraft_type: str, state: PerformanceState
    ) -> PerformancePoint:
        """Fuel flow, thrust, and drag for ``aircraft_type`` in ``state``.

        Raises :class:`UnknownAircraftError` if the type is unsupported.
        """

    @abstractmethod
    def estimate_phase(
        self,
        aircraft_type: str,
        phase: Phase,
        distance_nm: float,
        state: PerformanceState,
    ) -> PhaseEstimate:
        """Fuel burned and time elapsed for a ``phase`` segment of ``distance_nm``."""

    def fuel_flow(self, aircraft_type: str, state: PerformanceState) -> float:
        """Convenience: fuel flow (kg/s) only."""
        return self.performance(aircraft_type, state).fuel_flow_kgs
