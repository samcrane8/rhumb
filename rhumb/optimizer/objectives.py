"""Optimization objectives: functions from segment metrics to a non-negative cost."""

from __future__ import annotations

from typing import Callable

from .segment import SegmentMetrics

# An objective scores a segment; Dijkstra requires non-negative costs.
Objective = Callable[[SegmentMetrics], float]


def min_fuel(metrics: SegmentMetrics) -> float:
    """Minimize total fuel burned."""
    return metrics.fuel_kg


def min_time(metrics: SegmentMetrics) -> float:
    """Minimize total elapsed time."""
    return metrics.time_s


def min_cost(cost_index: float) -> Objective:
    """Minimize fuel plus a cost-index weighting of time (kg per minute).

    ``cost_index`` 0 reduces to minimum fuel; higher values weight time more.
    """
    if cost_index < 0:
        raise ValueError("cost_index must be non-negative")

    def objective(metrics: SegmentMetrics) -> float:
        return metrics.fuel_kg + cost_index * (metrics.time_s / 60.0)

    return objective
