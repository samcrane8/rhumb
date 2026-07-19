"""Route optimizer: minimum-cost lateral routing under wind and performance.

Composes `route-network` (graph), `wind-model` (`WindField`), and
`performance-model` (`PerformanceModel`) through their interfaces to find the
minimum-objective-cost route and emit a `flightplan-model` `Trajectory`.
Dependency-free: backends are injected. See ``openspec/specs/route-optimizer``.
"""

from __future__ import annotations

from .objectives import Objective, min_cost, min_fuel, min_time
from .optimize import NoRouteError, OptimizedRoute, optimize_route
from .profile import CruiseProfile
from .segment import SegmentMetrics, evaluate_segment

__all__ = [
    "CruiseProfile",
    "SegmentMetrics",
    "evaluate_segment",
    "Objective",
    "min_fuel",
    "min_time",
    "min_cost",
    "optimize_route",
    "OptimizedRoute",
    "NoRouteError",
]
