"""OpenAP-backed implementation of the performance-model interface.

OpenAP (https://github.com/junzis/openap) is an **optional** dependency, pulled
in via the ``performance`` extra (``pip install rhumb[performance]``). Importing
this module never requires OpenAP; only constructing
:class:`OpenApPerformanceModel` does.

This adapter is an integration layer over an optional dependency, so it is
validated by the OpenAP-gated tests (``tests/test_performance_openap.py``) rather
than unit coverage, and is omitted from the coverage floor (see pyproject.toml).
"""

from __future__ import annotations

from .base import (
    PerformanceModel,
    PerformancePoint,
    Phase,
    PhaseEstimate,
    UnknownAircraftError,
)
from .state import PerformanceState

_INSTALL_HINT = (
    "OpenAP is required for OpenApPerformanceModel. "
    "Install it with: pip install 'rhumb[performance]'"
)


class OpenApPerformanceModel(PerformanceModel):
    """Performance backend using OpenAP's fuel-flow, thrust, and drag models."""

    def __init__(self) -> None:
        try:
            from openap import Drag, FuelFlow, Thrust, aero, prop
        except ImportError as exc:  # pragma: no cover - trivial re-raise
            raise ImportError(_INSTALL_HINT) from exc

        self._FuelFlow = FuelFlow
        self._Thrust = Thrust
        self._Drag = Drag
        self._aero = aero
        self._supported = frozenset(prop.available_aircraft())
        # Per-aircraft model instances are cached lazily; they are relatively
        # expensive to build.
        self._cache: dict[str, tuple] = {}

    def supported_aircraft(self) -> frozenset[str]:
        return self._supported

    def _models(self, aircraft_type: str) -> tuple:
        key = aircraft_type.lower()
        if key not in self._supported:
            raise UnknownAircraftError(aircraft_type)
        if key not in self._cache:
            self._cache[key] = (
                self._FuelFlow(ac=key),
                self._Thrust(ac=key),
                self._Drag(ac=key),
            )
        return self._cache[key]

    def _tas_kt(self, state: PerformanceState) -> float:
        if state.tas_kt is not None:
            return state.tas_kt
        # Convert Mach to true airspeed at the given altitude via ISA.
        alt_m = state.altitude_ft * self._aero.ft
        return self._aero.mach2tas(state.mach, alt_m) / self._aero.kts

    def performance(
        self, aircraft_type: str, state: PerformanceState
    ) -> PerformancePoint:
        fuelflow, thrust, drag = self._models(aircraft_type)
        tas = self._tas_kt(state)
        return PerformancePoint(
            fuel_flow_kgs=float(
                fuelflow.enroute(mass=state.mass_kg, tas=tas, alt=state.altitude_ft)
            ),
            thrust_n=float(thrust.cruise(tas=tas, alt=state.altitude_ft)),
            drag_n=float(
                drag.clean(mass=state.mass_kg, tas=tas, alt=state.altitude_ft)
            ),
        )

    def estimate_phase(
        self,
        aircraft_type: str,
        phase: Phase,
        distance_nm: float,
        state: PerformanceState,
    ) -> PhaseEstimate:
        if distance_nm < 0:
            raise ValueError("distance_nm must be non-negative")
        point = self.performance(aircraft_type, state)
        tas = self._tas_kt(state)
        # Coarse first cut: constant representative state over the segment. A
        # stepwise integration can refine climb/descent later (see design.md).
        time_s = (distance_nm / tas) * 3600.0
        fuel_kg = point.fuel_flow_kgs * time_s
        return PhaseEstimate(fuel_kg=fuel_kg, time_s=time_s)
