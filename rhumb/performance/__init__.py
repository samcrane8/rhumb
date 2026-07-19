"""Aircraft performance: fuel flow, thrust, drag, per-phase estimates, emissions.

A backend-agnostic interface (:class:`PerformanceModel`) with an OpenAP-backed
implementation. Importing this package never requires the optional OpenAP
dependency; only constructing :class:`OpenApPerformanceModel` does. See
``openspec/specs/performance-model`` for the contract.
"""

from __future__ import annotations

from .base import (
    PerformanceModel,
    PerformancePoint,
    Phase,
    PhaseEstimate,
    UnknownAircraftError,
)
from .emissions import CO2_EMISSION_INDEX, co2_from_fuel
from .openap_backend import OpenApPerformanceModel
from .state import PerformanceState

__all__ = [
    "PerformanceState",
    "PerformanceModel",
    "PerformancePoint",
    "PhaseEstimate",
    "Phase",
    "UnknownAircraftError",
    "OpenApPerformanceModel",
    "CO2_EMISSION_INDEX",
    "co2_from_fuel",
]
