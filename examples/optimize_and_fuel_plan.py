"""Scenario: optimize a route plus its diversion, then build a dispatch fuel plan.

Chains route-optimizer -> fuel-planning: optimize the main leg (EGLL -> KJFK) and
the diversion to an alternate (KJFK -> KBOS), then stack the fuel policy and check
takeoff-weight feasibility.

Run:
    uv run python examples/optimize_and_fuel_plan.py
"""

from __future__ import annotations

from _common import performance_model

from rhumb.fuelplan import FuelPolicy, is_takeoff_feasible, plan_fuel
from rhumb.geo import Coordinate
from rhumb.navdata import Airway, Fix, RouteNetwork
from rhumb.optimizer import CruiseProfile, min_fuel, optimize_route
from rhumb.wind import CalmWindField

# A320-ish weights (kg).
OEW_KG = 42600
PAYLOAD_KG = 15000
MTOW_KG = 78000
HOLDING_FUEL_FLOW_KGS = 0.5


def main() -> None:
    network = RouteNetwork(
        [
            Fix("EGLL", Coordinate(51.47, -0.46)),
            Fix("DOGAL", Coordinate(54.0, -15.0)),
            Fix("KJFK", Coordinate(40.64, -73.78)),
            Fix("KBOS", Coordinate(42.36, -71.01)),  # alternate
        ],
        [
            Airway("NATZ", ["EGLL", "DOGAL", "KJFK"]),
            Airway("ALT1", ["KJFK", "KBOS"]),
        ],
    )
    profile = CruiseProfile("A320", mass_kg=65000, altitude_ft=37000, tas_kt=450)
    performance, label = performance_model()
    wind = CalmWindField()

    main_leg = optimize_route(network, "EGLL", "KJFK", wind, performance, profile, min_fuel)
    diversion = optimize_route(network, "KJFK", "KBOS", wind, performance, profile, min_fuel)

    plan = plan_fuel(
        trip_fuel_kg=main_leg.total_fuel_kg,
        alternate_fuel_kg=diversion.total_fuel_kg,
        holding_fuel_flow_kgs=HOLDING_FUEL_FLOW_KGS,
        policy=FuelPolicy(taxi_fuel_kg=200, contingency_fraction=0.05, final_reserve_minutes=30),
    )
    feasible = is_takeoff_feasible(OEW_KG, PAYLOAD_KG, plan.takeoff_kg, MTOW_KG)

    print(f"performance model : {label}")
    print(f"main route        : {' -> '.join(f.identifier for f in main_leg.fixes)}")
    print(f"alternate         : {' -> '.join(f.identifier for f in diversion.fixes)}")
    print("--- fuel plan (kg) ---")
    print(f"  taxi            : {plan.taxi_kg:8.0f}")
    print(f"  trip            : {plan.trip_kg:8.0f}")
    print(f"  contingency     : {plan.contingency_kg:8.0f}")
    print(f"  alternate       : {plan.alternate_kg:8.0f}")
    print(f"  final reserve   : {plan.final_reserve_kg:8.0f}")
    print(f"  block           : {plan.block_kg:8.0f}")
    print(f"  takeoff         : {plan.takeoff_kg:8.0f}")
    print(f"takeoff feasible  : {feasible} (TOW vs MTOW {MTOW_KG})")


if __name__ == "__main__":
    main()
