"""Shared helpers for the example scenarios.

Uses the OpenAP performance backend when the `performance` extra is installed,
and otherwise falls back to a constant-fuel-flow stub so every scenario runs
against the zero-dependency core (`uv sync`) out of the box.
"""

from __future__ import annotations


def performance_model():
    """Return ``(model, label)`` — OpenAP if available, else a constant stub."""
    try:
        from rhumb.performance import OpenApPerformanceModel

        return OpenApPerformanceModel(), "OpenAP"
    except ImportError:
        from rhumb.performance import (
            PerformanceModel,
            PerformancePoint,
            PhaseEstimate,
        )

        class _ConstantPerformance(PerformanceModel):
            def supported_aircraft(self):
                return frozenset({"A320"})

            def performance(self, aircraft_type, state):
                return PerformancePoint(0.72, 0.0, 0.0)  # ~narrowbody cruise kg/s

            def estimate_phase(self, aircraft_type, phase, distance_nm, state):
                return PhaseEstimate(0.0, 0.0)

        return _ConstantPerformance(), "constant stub (install rhumb[performance] for OpenAP)"
