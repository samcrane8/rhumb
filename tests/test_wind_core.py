"""Backend-independent wind-model requirements (run without the wind extra)."""

import sys

import pytest

from rhumb.geo import Coordinate
from rhumb.wind import (
    CalmWindField,
    GriddedWindField,
    WindSample,
    isa_temperature_c,
    load_grib2,
    pressure_altitude_ft,
    track_components,
)

POS = Coordinate(40, -70)


# --- ISA standard atmosphere -------------------------------------------------

def test_isa_sea_level():
    assert isa_temperature_c(0) == pytest.approx(15.0, abs=0.5)


def test_isa_tropopause():
    assert isa_temperature_c(36000) == pytest.approx(-56.5, abs=0.5)


def test_isa_isothermal_above_tropopause():
    assert isa_temperature_c(40000) == pytest.approx(-56.5, abs=0.5)
    assert isa_temperature_c(45000) == isa_temperature_c(40000)


def test_isa_decreases_with_altitude():
    assert isa_temperature_c(10000) < isa_temperature_c(0)


def test_pressure_altitude_reference_points():
    assert pressure_altitude_ft(1013.25) == pytest.approx(0.0, abs=1.0)
    # ~500 hPa is close to 18000 ft.
    assert pressure_altitude_ft(500) == pytest.approx(18289, rel=0.02)


def test_pressure_altitude_rejects_nonpositive():
    with pytest.raises(ValueError):
        pressure_altitude_ft(0)


# --- Calm-wind fallback ------------------------------------------------------

def test_calm_field_zero_wind_and_isa_temp():
    s = CalmWindField().sample(POS, 35000)
    assert s.u_kt == 0.0 and s.v_kt == 0.0
    assert s.temperature_c == pytest.approx(isa_temperature_c(35000))


def test_calm_field_is_a_windfield():
    from rhumb.wind import WindField

    assert isinstance(CalmWindField(), WindField)


# --- Gridded interpolation ---------------------------------------------------

def _simple_grid():
    # 2 levels x 2 lats x 2 lons. u = level index * 10, v = lat, t = lon (arbitrary
    # but distinct so interpolation is checkable).
    lats = [40.0, 50.0]
    lons = [-70.0, -60.0]
    alts = [10000.0, 30000.0]
    u = [[[0.0, 0.0], [0.0, 0.0]], [[20.0, 20.0], [20.0, 20.0]]]
    v = [[[1.0, 1.0], [3.0, 3.0]], [[1.0, 1.0], [3.0, 3.0]]]
    t = [[[-5.0, 5.0], [-5.0, 5.0]], [[-45.0, -35.0], [-45.0, -35.0]]]
    return GriddedWindField(lats, lons, alts, u, v, t)


def test_grid_value_at_node():
    g = _simple_grid()
    s = g.sample(Coordinate(40, -70), 10000)
    assert (s.u_kt, s.v_kt, s.temperature_c) == pytest.approx((0.0, 1.0, -5.0))
    s2 = g.sample(Coordinate(50, -60), 30000)
    assert (s2.u_kt, s2.v_kt, s2.temperature_c) == pytest.approx((20.0, 3.0, -35.0))


def test_grid_interpolates_between_nodes():
    g = _simple_grid()
    # Midpoint in all three axes.
    s = g.sample(Coordinate(45, -65), 20000)
    assert s.u_kt == pytest.approx(10.0)  # between 0 and 20
    assert s.v_kt == pytest.approx(2.0)   # between 1 and 3
    assert s.temperature_c == pytest.approx(-20.0)  # mean of corners


def test_grid_interior_value_bounded_by_neighbours():
    g = _simple_grid()
    s = g.sample(Coordinate(43, -66), 15000)
    assert 0.0 <= s.u_kt <= 20.0
    assert 1.0 <= s.v_kt <= 3.0


def test_grid_out_of_bounds_clamps():
    g = _simple_grid()
    corner = g.sample(Coordinate(40, -70), 10000)
    far = g.sample(Coordinate(0, -120), 0)  # well outside → clamps to that corner
    assert (far.u_kt, far.v_kt, far.temperature_c) == pytest.approx(
        (corner.u_kt, corner.v_kt, corner.temperature_c)
    )


def test_grid_rejects_non_ascending_axis():
    with pytest.raises(ValueError):
        GriddedWindField([50, 40], [-70], [10000], [[[0]]], [[[0]]], [[[0]]])


def test_grid_rejects_shape_mismatch():
    with pytest.raises(ValueError):
        GriddedWindField([40, 50], [-70], [10000], [[[0]]], [[[0]]], [[[0]]])


# --- Track-relative components -----------------------------------------------

def test_pure_tailwind_positive_along():
    # Track east (090); wind blowing toward east (u>0) is a tailwind.
    along, cross = track_components(WindSample(u_kt=30, v_kt=0, temperature_c=0), 90)
    assert along == pytest.approx(30)
    assert cross == pytest.approx(0, abs=1e-9)


def test_pure_headwind_negative_along():
    # Track east; wind toward west (u<0) is a headwind.
    along, _ = track_components(WindSample(u_kt=-30, v_kt=0, temperature_c=0), 90)
    assert along == pytest.approx(-30)


def test_crosswind_has_no_along_component():
    # Track east; wind blowing north is pure crosswind.
    along, cross = track_components(WindSample(u_kt=0, v_kt=25, temperature_c=0), 90)
    assert along == pytest.approx(0, abs=1e-9)
    assert abs(cross) == pytest.approx(25)


def test_northbound_tailwind():
    # Track north (000); wind blowing north (v>0) is a tailwind.
    along, cross = track_components(WindSample(u_kt=0, v_kt=20, temperature_c=0), 0)
    assert along == pytest.approx(20)
    assert cross == pytest.approx(0, abs=1e-9)


# --- Optional-dependency isolation -------------------------------------------

def test_import_does_not_require_wind_extra():
    import rhumb.wind  # noqa: F401


def test_load_grib2_without_extra_errors_clearly(monkeypatch):
    # Simulate the extra not being installed.
    monkeypatch.setitem(sys.modules, "xarray", None)
    monkeypatch.setitem(sys.modules, "cfgrib", None)
    with pytest.raises(ImportError, match="rhumb\\[wind\\]"):
        load_grib2("nonexistent.grib2")
