"""OpenAP-backed performance tests.

These exercise the real backend and are skipped when OpenAP (the optional
`performance` extra) is not installed, so the core suite and its coverage gate
never depend on the extra.
"""

import pytest

openap = pytest.importorskip("openap")

from rhumb.performance import (  # noqa: E402
    OpenApPerformanceModel,
    Phase,
    PerformanceState,
    UnknownAircraftError,
)

AC = "A320"


@pytest.fixture(scope="module")
def model():
    return OpenApPerformanceModel()


def test_supported_aircraft_non_empty(model):
    assert len(model.supported_aircraft()) > 0
    assert AC.lower() in model.supported_aircraft()


def test_unknown_aircraft_rejected(model):
    with pytest.raises(UnknownAircraftError):
        model.performance("ZZZZ", PerformanceState(60000, 35000, mach=0.78))


def test_point_query_returns_positive_values(model):
    pt = model.performance(AC, PerformanceState(60000, 35000, mach=0.78))
    assert pt.fuel_flow_kgs > 0
    assert pt.thrust_n > 0
    assert pt.drag_n > 0


def test_fuel_flow_non_decreasing_with_mass(model):
    light = model.fuel_flow(AC, PerformanceState(55000, 35000, mach=0.78))
    heavy = model.fuel_flow(AC, PerformanceState(70000, 35000, mach=0.78))
    assert heavy >= light


def test_mach_and_tas_inputs_are_consistent(model):
    # Mach 0.78 at FL350 is ~450 kt TAS; both input forms should agree closely.
    by_mach = model.fuel_flow(AC, PerformanceState(60000, 35000, mach=0.78))
    by_tas = model.fuel_flow(AC, PerformanceState(60000, 35000, tas_kt=450))
    assert by_mach == pytest.approx(by_tas, rel=0.05)


def test_cruise_segment_estimate_non_negative(model):
    est = model.estimate_phase(
        AC, Phase.CRUISE, 500, PerformanceState(60000, 35000, mach=0.78)
    )
    assert est.fuel_kg >= 0
    assert est.time_s >= 0


def test_longer_segment_burns_more_fuel(model):
    state = PerformanceState(60000, 35000, mach=0.78)
    short = model.estimate_phase(AC, Phase.CRUISE, 200, state)
    long = model.estimate_phase(AC, Phase.CRUISE, 800, state)
    assert long.fuel_kg >= short.fuel_kg
    assert long.time_s >= short.time_s


def test_negative_distance_rejected(model):
    with pytest.raises(ValueError):
        model.estimate_phase(
            AC, Phase.CRUISE, -1, PerformanceState(60000, 35000, mach=0.78)
        )
