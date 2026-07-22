"""Requirements for the dispatch-release capability."""

from datetime import datetime, timezone

import pytest

from rhumb.dispatch import (
    DispatchRequest,
    field15_route,
    format_eet,
    format_level,
    format_speed,
    to_icao_fpl,
    to_ofp,
)
from rhumb.fuelplan import FuelPolicy, plan_fuel
from rhumb.geo import Coordinate
from rhumb.navdata import Airway, Fix, RouteNetwork
from rhumb.optimizer import CruiseProfile, min_fuel, optimize_route
from rhumb.performance import (
    PerformanceModel,
    PerformancePoint,
    PhaseEstimate,
)
from rhumb.wind import CalmWindField


class _StubPerformance(PerformanceModel):
    def supported_aircraft(self):
        return frozenset({"A320"})

    def performance(self, aircraft_type, state):
        return PerformancePoint(0.7, 0.0, 0.0)

    def estimate_phase(self, aircraft_type, phase, distance_nm, state):
        return PhaseEstimate(0.0, 0.0)


PROFILE = CruiseProfile("A320", 65000, 37000, 450)


def _route(fixes_and_airway):
    fixes, airway = fixes_and_airway
    net = RouteNetwork(fixes, [airway])
    return optimize_route(
        net, fixes[0].identifier, fixes[-1].identifier,
        CalmWindField(), _StubPerformance(), PROFILE, min_fuel,
    )


def _egll_kjfk():
    fixes = [
        Fix("EGLL", Coordinate(51.47, -0.46)),
        Fix("DOGAL", Coordinate(54.0, -15.0)),
        Fix("KJFK", Coordinate(40.64, -73.78)),
    ]
    return fixes, Airway("NATZ", ["EGLL", "DOGAL", "KJFK"])


def _direct():
    fixes = [Fix("EGLL", Coordinate(51.47, -0.46)), Fix("KJFK", Coordinate(40.64, -73.78))]
    return fixes, Airway("D", ["EGLL", "KJFK"])


def _request(fixes_and_airway=None, alternates=()):
    route = _route(fixes_and_airway or _egll_kjfk())
    plan = plan_fuel(route.total_fuel_kg, 900, 0.5, FuelPolicy(taxi_fuel_kg=200))
    return DispatchRequest(
        callsign="BAW123",
        aircraft_type="A320",
        wake_category="M",
        equipment="SDE3FGHIRWY/LB1",
        departure="EGLL",
        destination="KJFK",
        eobt=datetime(2026, 7, 22, 12, 0, tzinfo=timezone.utc),
        cruise_tas_kt=450,
        cruise_level_ft=37000,
        route=route,
        fuel_plan=plan,
        alternates=alternates,
    )


# --- ICAO field formatting ---------------------------------------------------

def test_format_speed():
    assert format_speed(450) == "N0450"


def test_format_level():
    assert format_level(37000) == "F370"


def test_format_eet():
    assert format_eet(24120) == "0642"


# --- Field 15 route ----------------------------------------------------------

def test_field15_with_enroute_fixes():
    f15 = field15_route(_request())
    assert f15.startswith("N0450F370")
    assert "DOGAL" in f15
    assert "KJFK" not in f15  # destination is not an enroute fix


def test_field15_direct_route():
    f15 = field15_route(_request(_direct()))
    assert "DCT" in f15
    assert "DOGAL" not in f15


# --- ICAO FPL message --------------------------------------------------------

def test_fpl_message_content():
    fpl = to_icao_fpl(_request(alternates=("KBOS",)))
    assert "EGLL1200" in fpl          # departure + off-blocks time
    assert "KJFK" in fpl
    assert "KBOS" in fpl              # alternate
    assert "DOF/260722" in fpl
    assert fpl.startswith("(FPL-BAW123")


def test_fpl_contains_total_eet_at_destination():
    req = _request()
    eet = format_eet(req.route.total_time_s)
    assert f"KJFK{eet}" in to_icao_fpl(req)


def test_fpl_no_alternate():
    fpl = to_icao_fpl(_request(alternates=()))
    assert "EGLL" in fpl and "KJFK" in fpl
    assert "KBOS" not in fpl


# --- Operational flight plan -------------------------------------------------

def test_ofp_content():
    req = _request()
    ofp = to_ofp(req)
    assert "BAW123" in ofp
    assert "EGLL -> DOGAL -> KJFK" in ofp
    assert f"{round(req.fuel_plan.block_kg)}" in ofp


def test_ofp_shows_alternate_when_present():
    assert "KBOS" in to_ofp(_request(alternates=("KBOS",)))


def test_ofp_no_alternate_says_none():
    assert "none" in to_ofp(_request(alternates=()))
