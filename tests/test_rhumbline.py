"""Requirement: rhumb-line distance and bearing."""

import pytest

from rhumb.geo import (
    Coordinate,
    great_circle_distance,
    rhumb_bearing,
    rhumb_distance,
)


def test_rhumb_distance_ge_great_circle_at_high_latitude():
    a, b = Coordinate(60, 0), Coordinate(60, 40)
    assert rhumb_distance(a, b).nm >= great_circle_distance(a, b).nm


def test_constant_latitude_rhumb_bearing_is_east():
    assert rhumb_bearing(Coordinate(10, 0), Coordinate(10, 20)) == pytest.approx(90.0)


def test_meridian_rhumb_bearing_is_north():
    assert rhumb_bearing(Coordinate(0, 5), Coordinate(10, 5)) == pytest.approx(0.0)


def test_constant_latitude_distance_matches_parallel_length():
    # Along the 60N parallel, 20 deg of longitude ~ 20*60*cos(60) = 600 nm.
    d = rhumb_distance(Coordinate(60, 0), Coordinate(60, 20))
    assert d.nm == pytest.approx(600, rel=0.01)


def test_rhumb_antimeridian_short_way():
    d = rhumb_distance(Coordinate(0, 170), Coordinate(0, -170))
    assert d.nm == pytest.approx(1200, rel=0.02)
