"""Requirement: Coordinate representation and validation."""

import pytest

from rhumb.geo import Coordinate


def test_valid_coordinate_accepted():
    c = Coordinate(40.0, -73.0)
    assert c.latitude == 40.0
    assert c.longitude == -73.0


def test_out_of_range_latitude_rejected():
    with pytest.raises(ValueError):
        Coordinate(91.0, 0.0)


def test_out_of_range_longitude_rejected():
    with pytest.raises(ValueError):
        Coordinate(0.0, 181.0)


def test_boundary_values_accepted():
    for c in (Coordinate(90, 180), Coordinate(-90, -180)):
        assert isinstance(c, Coordinate)
