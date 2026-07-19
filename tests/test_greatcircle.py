"""Requirements: great-circle distance, bearing, intermediate points, destination point."""

import pytest

from rhumb.geo import (
    Coordinate,
    Distance,
    destination_point,
    great_circle_distance,
    initial_bearing,
    intermediate_point,
)

JFK = Coordinate(40.6398, -73.7789)
LHR = Coordinate(51.4706, -0.4619)


# --- Great-circle distance ---------------------------------------------------

def test_reference_jfk_lhr_within_half_percent():
    # Published great-circle reference: ~3000 nm.
    nm = great_circle_distance(JFK, LHR).nm
    assert nm == pytest.approx(3000, rel=0.005)


def test_zero_distance_for_identical_coordinates():
    assert great_circle_distance(JFK, JFK).nm == pytest.approx(0.0, abs=1e-9)


def test_antimeridian_crossing_takes_short_way():
    # 20 degrees of separation on the equator (~1200 nm), not 340 degrees.
    d = great_circle_distance(Coordinate(0, 170), Coordinate(0, -170))
    one_degree_nm = great_circle_distance(Coordinate(0, 0), Coordinate(0, 1)).nm
    assert d.nm == pytest.approx(20 * one_degree_nm, rel=0.01)
    assert d.nm == pytest.approx(1200, rel=0.02)


def test_distance_unit_accessors_consistent():
    d = Distance.from_nm(100)
    assert d.nm == pytest.approx(100)
    assert d.km == pytest.approx(185.2)
    assert d.m == pytest.approx(185_200)


# --- Bearing -----------------------------------------------------------------

def test_due_east_initial_bearing():
    assert initial_bearing(Coordinate(0, 0), Coordinate(0, 10)) == pytest.approx(90.0)


def test_due_north_bearing_along_meridian():
    assert initial_bearing(Coordinate(0, 0), Coordinate(10, 0)) == pytest.approx(0.0)


def test_bearing_normalised_to_0_360():
    b = initial_bearing(Coordinate(0, 0), Coordinate(0, -10))  # due west
    assert 0.0 <= b < 360.0
    assert b == pytest.approx(270.0)


# --- Intermediate points -----------------------------------------------------

def test_midpoint_at_half_distance():
    mid = intermediate_point(Coordinate(0, 0), Coordinate(0, 10), 0.5)
    assert mid.latitude == pytest.approx(0.0, abs=1e-9)
    assert mid.longitude == pytest.approx(5.0, abs=1e-6)


def test_endpoints_at_fraction_0_and_1():
    a, b = Coordinate(10, 20), Coordinate(30, 40)
    p0 = intermediate_point(a, b, 0.0)
    p1 = intermediate_point(a, b, 1.0)
    assert (p0.latitude, p0.longitude) == pytest.approx((a.latitude, a.longitude), abs=1e-6)
    assert (p1.latitude, p1.longitude) == pytest.approx((b.latitude, b.longitude), abs=1e-6)


# --- Destination point -------------------------------------------------------

def test_destination_east_from_equator():
    dest = destination_point(Coordinate(0, 0), 90.0, Distance.from_nm(600))
    assert dest.latitude == pytest.approx(0.0, abs=1e-9)
    assert dest.longitude == pytest.approx(10.0, rel=0.01)


def test_destination_roundtrips_with_distance_and_bearing():
    start = Coordinate(34.05, -118.24)
    bearing, dist = 65.0, Distance.from_nm(1234)
    dest = destination_point(start, bearing, dist)
    assert great_circle_distance(start, dest).nm == pytest.approx(1234, rel=1e-4)
    assert initial_bearing(start, dest) == pytest.approx(65.0, abs=0.5)
