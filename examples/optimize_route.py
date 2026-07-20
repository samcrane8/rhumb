"""Scenario: optimize a North Atlantic route (EGLL -> KJFK) and print the 4D plan.

Run:
    uv run python examples/optimize_route.py
    uv run --extra performance python examples/optimize_route.py   # real OpenAP fuel burn
"""

from __future__ import annotations

from datetime import datetime, timezone

from _common import performance_model

from rhumb.geo import Coordinate
from rhumb.navdata import Airway, Fix, RouteNetwork
from rhumb.optimizer import CruiseProfile, min_cost, optimize_route
from rhumb.wind import CalmWindField


def main() -> None:
    network = RouteNetwork(
        [
            Fix("EGLL", Coordinate(51.47, -0.46)),
            Fix("DOGAL", Coordinate(54.0, -15.0)),
            Fix("KJFK", Coordinate(40.64, -73.78)),
        ],
        [Airway("NATZ", ["EGLL", "DOGAL", "KJFK"])],
    )
    profile = CruiseProfile("A320", mass_kg=65000, altitude_ft=37000, tas_kt=450)
    performance, label = performance_model()

    route = optimize_route(
        network,
        "EGLL",
        "KJFK",
        wind=CalmWindField(),
        performance=performance,
        profile=profile,
        objective=min_cost(cost_index=30),
    )

    departure = datetime(2026, 7, 20, 12, 0, tzinfo=timezone.utc)
    trajectory = route.to_trajectory(departure)

    print(f"performance model : {label}")
    print(f"route             : {' -> '.join(f.identifier for f in route.fixes)}")
    print(f"total time        : {route.total_time_s / 3600:.1f} h")
    print(f"total fuel        : {route.total_fuel_kg / 1000:.1f} t")
    print(f"departure         : {departure.isoformat()}")
    print(f"arrival           : {trajectory.points[-1].time.isoformat()}")


if __name__ == "__main__":
    main()
