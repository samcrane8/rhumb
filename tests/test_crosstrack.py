"""Requirement: cross-track and along-track distance."""

import pytest

from rhumb.geo import (
    Coordinate,
    along_track_distance,
    cross_track_distance,
    great_circle_distance,
)

START = Coordinate(0, 0)
END = Coordinate(0, 20)


def test_point_on_path_has_zero_cross_track():
    on_path = Coordinate(0, 10)
    assert cross_track_distance(on_path, START, END).nm == pytest.approx(0.0, abs=1e-6)


def test_point_off_path_has_nonzero_signed_cross_track():
    north = cross_track_distance(Coordinate(1, 10), START, END)
    south = cross_track_distance(Coordinate(-1, 10), START, END)
    assert north.nm != pytest.approx(0.0, abs=1.0)
    # Opposite sides of the path carry opposite signs.
    assert north.m * south.m < 0


def test_along_track_of_point_on_path():
    at = along_track_distance(Coordinate(0, 10), START, END)
    expected = great_circle_distance(START, Coordinate(0, 10)).nm
    assert at.nm == pytest.approx(expected, rel=1e-3)
