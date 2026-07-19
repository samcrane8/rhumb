"""Minimum-cost lateral routing over the network, and its result."""

from __future__ import annotations

import heapq
from dataclasses import dataclass
from datetime import datetime, timedelta

from ..model import Trajectory, TrajectoryPoint
from ..navdata import Fix, RouteNetwork
from ..performance import PerformanceModel
from ..wind import WindField
from .objectives import Objective
from .profile import CruiseProfile
from .segment import SegmentMetrics, evaluate_segment


class NoRouteError(ValueError):
    """Raised when no path connects the origin and destination fixes."""


@dataclass(frozen=True)
class OptimizedRoute:
    """The optimizer's result: ordered fixes, per-leg metrics, and totals."""

    fixes: tuple[Fix, ...]
    legs: tuple[SegmentMetrics, ...]
    cruise_altitude_ft: float

    @property
    def total_fuel_kg(self) -> float:
        return sum(leg.fuel_kg for leg in self.legs)

    @property
    def total_time_s(self) -> float:
        return sum(leg.time_s for leg in self.legs)

    def to_trajectory(self, departure_time: datetime) -> Trajectory:
        """A 4D trajectory with timestamps accumulated from ``departure_time``."""
        points = [
            TrajectoryPoint(self.fixes[0].position, self.cruise_altitude_ft, departure_time)
        ]
        t = departure_time
        for fix, leg in zip(self.fixes[1:], self.legs):
            t = t + timedelta(seconds=leg.time_s)
            points.append(TrajectoryPoint(fix.position, self.cruise_altitude_ft, t))
        return Trajectory(points)


def optimize_route(
    network: RouteNetwork,
    origin: str,
    destination: str,
    wind: WindField,
    performance: PerformanceModel,
    profile: CruiseProfile,
    objective: Objective,
) -> OptimizedRoute:
    """Find the minimum-objective-cost route from ``origin`` to ``destination``.

    Uses Dijkstra over the network; segment costs come from ``objective`` applied
    to wind/performance-evaluated metrics. Raises :class:`NoRouteError` if the
    destination is unreachable.
    """
    network.fix(origin)
    network.fix(destination)

    best: dict[str, float] = {origin: 0.0}
    prev: dict[str, tuple[str, SegmentMetrics]] = {}
    visited: set[str] = set()
    queue: list[tuple[float, str]] = [(0.0, origin)]

    while queue:
        cost, node = heapq.heappop(queue)
        if node in visited:
            # Stale heap entry for an already-finalized node (standard Dijkstra guard).
            continue  # pragma: no cover
        visited.add(node)
        if node == destination:
            break
        node_fix = network.fix(node)
        for seg in network.neighbours(node):
            if seg.neighbour in visited:
                continue
            metrics = evaluate_segment(
                node_fix, network.fix(seg.neighbour), wind, performance, profile
            )
            new_cost = cost + objective(metrics)
            if new_cost < best.get(seg.neighbour, float("inf")):
                best[seg.neighbour] = new_cost
                prev[seg.neighbour] = (node, metrics)
                heapq.heappush(queue, (new_cost, seg.neighbour))

    if destination not in visited:
        raise NoRouteError(f"no route from {origin!r} to {destination!r}")

    fix_ids = [destination]
    legs: list[SegmentMetrics] = []
    node = destination
    while node != origin:
        parent, metrics = prev[node]
        legs.append(metrics)
        fix_ids.append(parent)
        node = parent
    fix_ids.reverse()
    legs.reverse()

    return OptimizedRoute(
        fixes=tuple(network.fix(fid) for fid in fix_ids),
        legs=tuple(legs),
        cruise_altitude_ft=profile.altitude_ft,
    )
