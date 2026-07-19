"""Requirements for the route-optimizer capability.

Backends are injected as interfaces: a stub PerformanceModel and simple
WindField implementations, so these run dependency-free (no OpenAP/cfgrib).
"""

from datetime import datetime, timedelta, timezone

import pytest

from rhumb.geo import Coordinate
from rhumb.model import Trajectory
from rhumb.navdata import Airway, Fix, RouteNetwork
from rhumb.performance import (
    PerformanceModel,
    PerformancePoint,
    PhaseEstimate,
    PerformanceState,
)
from rhumb.wind import CalmWindField, WindField, WindSample
from rhumb.optimizer import (
    CruiseProfile,
    NoRouteError,
    SegmentMetrics,
    evaluate_segment,
    min_cost,
    min_fuel,
    min_time,
    optimize_route,
)


# --- Test doubles ------------------------------------------------------------

class StubPerformance(PerformanceModel):
    """Constant fuel-flow performance model."""

    def __init__(self, fuel_flow_kgs: float = 1.0):
        self._ff = fuel_flow_kgs

    def supported_aircraft(self):
        return frozenset({"T1"})

    def performance(self, aircraft_type, state):
        return PerformancePoint(self._ff, 0.0, 0.0)

    def estimate_phase(self, aircraft_type, phase, distance_nm, state):
        return PhaseEstimate(0.0, 0.0)


class ConstantWind(WindField):
    """Uniform wind everywhere."""

    def __init__(self, u_kt=0.0, v_kt=0.0):
        self._u, self._v = u_kt, v_kt

    def sample(self, position, altitude_ft):
        return WindSample(self._u, self._v, -50.0)


class LatitudeWind(WindField):
    """Strong eastward tailwind only on one side of latitude 40."""

    def __init__(self, favour_north: bool):
        self._north = favour_north

    def sample(self, position, altitude_ft):
        fast = (position.latitude > 40) if self._north else (position.latitude < 40)
        return WindSample(300.0 if fast else 0.0, 0.0, -50.0)


PROFILE = CruiseProfile("T1", mass_kg=60000, altitude_ft=35000, tas_kt=450)
PERF = StubPerformance(fuel_flow_kgs=1.0)

O = Fix("O", Coordinate(40, -70))
Z = Fix("Z", Coordinate(40, -50))


# --- Segment evaluation ------------------------------------------------------

def test_tailwind_shortens_time_and_fuel_vs_calm():
    calm = evaluate_segment(O, Z, CalmWindField(), PERF, PROFILE)
    tail = evaluate_segment(O, Z, ConstantWind(u_kt=50), PERF, PROFILE)  # eastbound
    assert tail.time_s < calm.time_s
    assert tail.fuel_kg < calm.fuel_kg
    assert tail.ground_speed_kt > calm.ground_speed_kt


def test_headwind_lengthens_time_and_fuel_vs_calm():
    calm = evaluate_segment(O, Z, CalmWindField(), PERF, PROFILE)
    head = evaluate_segment(O, Z, ConstantWind(u_kt=-50), PERF, PROFILE)
    assert head.time_s > calm.time_s
    assert head.fuel_kg > calm.fuel_kg


def test_extreme_headwind_stays_finite_and_positive():
    m = evaluate_segment(O, Z, ConstantWind(u_kt=-1000), PERF, PROFILE)
    assert m.time_s > 0
    assert m.time_s != float("inf")
    assert m.ground_speed_kt > 0


# --- Objectives --------------------------------------------------------------

def _metrics(time_s, fuel_kg):
    return SegmentMetrics(distance=None, ground_speed_kt=450, time_s=time_s, fuel_kg=fuel_kg)


def test_min_fuel_scores_by_fuel():
    assert min_fuel(_metrics(100, 5)) < min_fuel(_metrics(100, 9))


def test_min_time_scores_by_time():
    assert min_time(_metrics(80, 9)) < min_time(_metrics(120, 5))


def test_cost_index_weights_time_more():
    m = _metrics(600, 10)  # 10 min, 10 kg
    low = min_cost(1)(m)
    high = min_cost(10)(m)
    assert high > low  # more time weighting -> higher cost


def test_min_cost_zero_index_is_min_fuel():
    m = _metrics(600, 10)
    assert min_cost(0)(m) == pytest.approx(min_fuel(m))


def test_min_cost_rejects_negative_index():
    with pytest.raises(ValueError):
        min_cost(-1)


# --- Routing -----------------------------------------------------------------

def _two_path_network(north_pos, south_pos):
    fixes = [O, Z, Fix("N", north_pos), Fix("S", south_pos)]
    airways = [Airway("NORTH", ["O", "N", "Z"]), Airway("SOUTH", ["O", "S", "Z"])]
    return RouteNetwork(fixes, airways)


def test_optimal_path_begins_origin_ends_destination():
    net = _two_path_network(Coordinate(45, -60), Coordinate(35, -60))
    route = optimize_route(net, "O", "Z", CalmWindField(), PERF, PROFILE, min_fuel)
    assert route.fixes[0].identifier == "O"
    assert route.fixes[-1].identifier == "Z"


def test_lower_cost_alternative_preferred():
    # North fix sits near the direct line (shorter); south is far (longer).
    net = _two_path_network(Coordinate(41, -60), Coordinate(30, -60))
    route = optimize_route(net, "O", "Z", CalmWindField(), PERF, PROFILE, min_fuel)
    assert "N" in [f.identifier for f in route.fixes]


def test_wind_changes_the_chosen_route():
    # Symmetric geometry so wind alone decides.
    net = _two_path_network(Coordinate(45, -60), Coordinate(35, -60))
    north = optimize_route(net, "O", "Z", LatitudeWind(favour_north=True), PERF, PROFILE, min_time)
    south = optimize_route(net, "O", "Z", LatitudeWind(favour_north=False), PERF, PROFILE, min_time)
    north_ids = [f.identifier for f in north.fixes]
    south_ids = [f.identifier for f in south.fixes]
    assert "N" in north_ids and "S" not in north_ids
    assert "S" in south_ids and "N" not in south_ids


def test_no_path_raises():
    net = RouteNetwork([O, Z])  # no airways connecting them
    with pytest.raises(NoRouteError):
        optimize_route(net, "O", "Z", CalmWindField(), PERF, PROFILE, min_fuel)


def test_revisited_intermediate_node_is_skipped():
    # M is reachable from both P and Q (pushed twice); the stale heap entry must
    # be skipped when popped. M is not the destination, so the guard is exercised.
    fixes = [O, Z, Fix("P", Coordinate(43, -63)), Fix("Q", Coordinate(37, -63)), Fix("M", Coordinate(40, -58))]
    airways = [Airway("A1", ["O", "P", "M"]), Airway("A2", ["O", "Q", "M"]), Airway("A3", ["M", "Z"])]
    route = optimize_route(RouteNetwork(fixes, airways), "O", "Z", CalmWindField(), PERF, PROFILE, min_fuel)
    ids = [f.identifier for f in route.fixes]
    assert ids[0] == "O" and ids[-1] == "Z" and "M" in ids


@pytest.mark.parametrize("kwargs", [
    {"aircraft_type": "T1", "mass_kg": 60000, "altitude_ft": 35000, "tas_kt": 0},
    {"aircraft_type": "T1", "mass_kg": 0, "altitude_ft": 35000, "tas_kt": 450},
])
def test_cruise_profile_validation(kwargs):
    with pytest.raises(ValueError):
        CruiseProfile(**kwargs)


# --- Result & trajectory -----------------------------------------------------

def test_totals_equal_sum_of_legs():
    net = _two_path_network(Coordinate(45, -60), Coordinate(35, -60))
    route = optimize_route(net, "O", "Z", CalmWindField(), PERF, PROFILE, min_fuel)
    assert route.total_fuel_kg == pytest.approx(sum(l.fuel_kg for l in route.legs))
    assert route.total_time_s == pytest.approx(sum(l.time_s for l in route.legs))
    assert len(route.legs) == len(route.fixes) - 1


def test_trajectory_timestamps_accumulate_from_departure():
    net = _two_path_network(Coordinate(45, -60), Coordinate(35, -60))
    route = optimize_route(net, "O", "Z", CalmWindField(), PERF, PROFILE, min_fuel)
    dep = datetime(2026, 7, 19, 12, 0, tzinfo=timezone.utc)
    traj = route.to_trajectory(dep)
    assert isinstance(traj, Trajectory)
    assert traj.points[0].time == dep
    # Each subsequent point is later by that leg's time.
    for i, leg in enumerate(route.legs):
        expected = traj.points[i].time + timedelta(seconds=leg.time_s)
        assert traj.points[i + 1].time == expected
    # All points at cruise altitude.
    assert all(p.altitude_ft == PROFILE.altitude_ft for p in traj.points)
