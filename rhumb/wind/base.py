"""The backend-agnostic wind-field interface."""

from __future__ import annotations

from abc import ABC, abstractmethod

from ..geo import Coordinate
from .sample import WindSample


class WindField(ABC):
    """Interface every wind data source implements.

    Consumers (notably ``route-optimizer``) depend on this abstraction, not on
    any particular source — a calm fallback, an interpolated forecast grid, or a
    licensed met feed all satisfy the same contract.
    """

    @abstractmethod
    def sample(self, position: Coordinate, altitude_ft: float) -> WindSample:
        """The wind and temperature at ``position`` and ``altitude_ft``."""
