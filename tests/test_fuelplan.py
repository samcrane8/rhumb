"""Requirements for the fuel-planning capability."""

import pytest

from rhumb.fuelplan import (
    FuelPlan,
    FuelPolicy,
    is_takeoff_feasible,
    max_payload_kg,
    plan_fuel,
    takeoff_weight_kg,
)

# Holding fuel flow ~0.5 kg/s (≈30 kg/min), a representative narrowbody figure.
HOLD = 0.5


# --- Fuel breakdown and totals ----------------------------------------------

def test_reference_worked_example():
    policy = FuelPolicy(taxi_fuel_kg=200, contingency_fraction=0.05, final_reserve_minutes=30)
    plan = plan_fuel(trip_fuel_kg=15000, alternate_fuel_kg=2000, holding_fuel_flow_kgs=HOLD, policy=policy)
    assert plan.contingency_kg == pytest.approx(750)          # 5% of 15000
    assert plan.final_reserve_kg == pytest.approx(0.5 * 30 * 60)  # 900
    assert plan.block_kg == pytest.approx(200 + 15000 + 750 + 2000 + 900)  # 18850
    assert plan.takeoff_kg == pytest.approx(plan.block_kg - 200)
    assert plan.minimum_block_kg == pytest.approx(plan.block_kg)  # extra 0


def test_block_is_sum_of_components():
    plan = FuelPlan(taxi_kg=200, trip_kg=15000, contingency_kg=750,
                    alternate_kg=2000, final_reserve_kg=900, extra_kg=300)
    assert plan.block_kg == pytest.approx(200 + 15000 + 750 + 2000 + 900 + 300)


def test_takeoff_excludes_taxi():
    plan = plan_fuel(10000, 1500, HOLD, FuelPolicy(taxi_fuel_kg=250))
    assert plan.takeoff_kg == pytest.approx(plan.block_kg - 250)


def test_minimum_block_excludes_extra():
    plan = plan_fuel(10000, 1500, HOLD, FuelPolicy(extra_fuel_kg=500))
    assert plan.minimum_block_kg == pytest.approx(plan.block_kg - 500)


# --- Contingency policy ------------------------------------------------------

def test_contingency_percentage_of_trip():
    plan = plan_fuel(15000, 0, HOLD, FuelPolicy(contingency_fraction=0.05, contingency_min_minutes=0))
    assert plan.contingency_kg == pytest.approx(750)


def test_time_based_contingency_dominates():
    # 5% of 5000 = 250; time floor = 0.5 kg/s * 20 min * 60 = 600 -> dominates.
    plan = plan_fuel(5000, 0, HOLD, FuelPolicy(contingency_fraction=0.05, contingency_min_minutes=20))
    assert plan.contingency_kg == pytest.approx(600)


def test_invalid_contingency_fraction_rejected():
    with pytest.raises(ValueError):
        FuelPolicy(contingency_fraction=1.5)


def test_negative_policy_parameter_rejected():
    with pytest.raises(ValueError):
        FuelPolicy(taxi_fuel_kg=-1)


# --- Final reserve -----------------------------------------------------------

def test_final_reserve_from_flow_and_time():
    plan = plan_fuel(10000, 0, 0.4, FuelPolicy(final_reserve_minutes=45))
    assert plan.final_reserve_kg == pytest.approx(0.4 * 45 * 60)


# --- Alternate ---------------------------------------------------------------

def test_alternate_fuel_included():
    plan = plan_fuel(10000, 1800, HOLD, FuelPolicy())
    assert plan.alternate_kg == pytest.approx(1800)


def test_no_alternate_is_zero():
    plan = plan_fuel(10000, 0, HOLD, FuelPolicy())
    assert plan.alternate_kg == 0


# --- Validation --------------------------------------------------------------

@pytest.mark.parametrize("kwargs", [
    {"trip_fuel_kg": -1, "alternate_fuel_kg": 0, "holding_fuel_flow_kgs": HOLD},
    {"trip_fuel_kg": 100, "alternate_fuel_kg": -1, "holding_fuel_flow_kgs": HOLD},
    {"trip_fuel_kg": 100, "alternate_fuel_kg": 0, "holding_fuel_flow_kgs": -1},
])
def test_plan_fuel_rejects_negative_inputs(kwargs):
    with pytest.raises(ValueError):
        plan_fuel(policy=FuelPolicy(), **kwargs)


# --- Weight feasibility ------------------------------------------------------

def test_takeoff_weight_sum():
    assert takeoff_weight_kg(42000, 15000, 18650) == pytest.approx(75650)


def test_feasible_takeoff():
    assert is_takeoff_feasible(42000, 15000, 18650, mtow_kg=78000) is True


def test_overweight_takeoff_infeasible():
    assert is_takeoff_feasible(42000, 15000, 18650, mtow_kg=75000) is False


def test_max_payload_from_limits():
    assert max_payload_kg(mtow_kg=78000, oew_kg=42000, takeoff_fuel_kg=18650) == pytest.approx(17350)


def test_takeoff_weight_rejects_negative():
    with pytest.raises(ValueError):
        takeoff_weight_kg(-1, 15000, 18650)
