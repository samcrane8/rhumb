"""Requirements for the flightplan-model capability."""

from datetime import datetime, timezone

import pytest

from rhumb.geo import Coordinate, great_circle_distance
from rhumb.model import (
    FlightContext,
    Leg,
    Route,
    Trajectory,
    TrajectoryPoint,
    Waypoint,
)

A = Waypoint(Coordinate(0, 0), "A")
B = Waypoint(Coordinate(0, 10), "B")
C = Waypoint(Coordinate(10, 10), "C")


# --- Waypoint ----------------------------------------------------------------

def test_named_waypoint_with_altitude():
    wp = Waypoint(Coordinate(40.6398, -73.7789), "JFK", 13)
    assert wp.identifier == "JFK"
    assert wp.altitude_ft == 13
    assert wp.position.latitude == pytest.approx(40.6398)


def test_unnamed_enroute_waypoint():
    wp = Waypoint(Coordinate(50, -30))
    assert wp.identifier is None
    assert wp.altitude_ft is None


# --- Leg ---------------------------------------------------------------------

def test_leg_distance_and_bearing():
    leg = Leg(Waypoint(Coordinate(0, 0)), Waypoint(Coordinate(0, 10)))
    expected = great_circle_distance(Coordinate(0, 0), Coordinate(0, 10))
    assert leg.distance.nm == pytest.approx(expected.nm)
    assert leg.initial_bearing == pytest.approx(90.0)


# --- Route -------------------------------------------------------------------

def test_route_legs_in_order():
    route = Route([A, B, C])
    legs = route.legs
    assert len(legs) == 2
    assert legs[0].origin is A and legs[0].destination is B
    assert legs[1].origin is B and legs[1].destination is C


def test_total_distance_is_sum_of_legs():
    route = Route([A, B, C])
    assert route.total_distance.m == pytest.approx(
        sum(leg.distance.m for leg in route.legs)
    )


def test_single_waypoint_route_rejected():
    with pytest.raises(ValueError):
        Route([A])


# --- Trajectory --------------------------------------------------------------

def test_trajectory_point_carries_4d_state():
    t = datetime(2026, 7, 19, 12, 0, tzinfo=timezone.utc)
    p = TrajectoryPoint(Coordinate(50, -30), 35000, t)
    assert p.altitude_ft == 35000
    assert p.time == t


def test_naive_timestamp_rejected():
    with pytest.raises(ValueError):
        TrajectoryPoint(Coordinate(50, -30), 35000, datetime(2026, 7, 19, 12, 0))


# --- Flight context ----------------------------------------------------------

def test_flight_context_captures_inputs():
    ctx = FlightContext("A320", payload_kg=12000, cruise_level_ft=37000, cost_index=30)
    assert ctx.aircraft_type == "A320"
    assert ctx.payload_kg == 12000
    assert ctx.cruise_level_ft == 37000
    assert ctx.cost_index == 30


# --- Serialization -----------------------------------------------------------

def _ts(hour):
    return datetime(2026, 7, 19, hour, 0, tzinfo=timezone.utc)


@pytest.mark.parametrize(
    "value",
    [
        Waypoint(Coordinate(40.6398, -73.7789), "JFK", 13),
        Waypoint(Coordinate(50, -30)),
        Leg(A, B),
        Route([A, B, C]),
        Trajectory(
            [
                TrajectoryPoint(Coordinate(0, 0), 0, _ts(12)),
                TrajectoryPoint(Coordinate(0, 10), 35000, _ts(13)),
            ]
        ),
        FlightContext("A320", 12000, 37000, 30),
    ],
)
def test_round_trips_through_serialization(value):
    restored = type(value).from_dict(value.to_dict())
    assert restored == value


@pytest.mark.parametrize(
    "value",
    [
        Waypoint(Coordinate(0, 0)),
        Leg(A, B),
        Route([A, B]),
        Trajectory([TrajectoryPoint(Coordinate(0, 0), 0, _ts(12))]),
        FlightContext("A320", 12000, 37000, 30),
    ],
)
def test_serialized_form_carries_schema_version(value):
    assert "schema_version" in value.to_dict()
