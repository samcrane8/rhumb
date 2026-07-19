"""Backend-independent performance-model requirements (run without OpenAP).

Covers: the interface contract (via a test-double backend), PerformanceState
validation, CO2 emissions, and the optional-dependency isolation guarantees.
"""

import sys

import pytest

from rhumb.performance import (
    CO2_EMISSION_INDEX,
    OpenApPerformanceModel,
    PerformanceModel,
    PerformancePoint,
    Phase,
    PhaseEstimate,
    PerformanceState,
    UnknownAircraftError,
    co2_from_fuel,
)


# --- PerformanceState --------------------------------------------------------

def test_state_accepts_mach_only():
    s = PerformanceState(mass_kg=60000, altitude_ft=35000, mach=0.78)
    assert s.mach == 0.78 and s.tas_kt is None


def test_state_accepts_tas_only():
    s = PerformanceState(mass_kg=60000, altitude_ft=35000, tas_kt=450)
    assert s.tas_kt == 450 and s.mach is None


@pytest.mark.parametrize(
    "kwargs",
    [
        {"mass_kg": 60000, "altitude_ft": 35000},  # neither speed
        {"mass_kg": 60000, "altitude_ft": 35000, "mach": 0.78, "tas_kt": 450},  # both
        {"mass_kg": 0, "altitude_ft": 35000, "mach": 0.78},  # non-positive mass
        {"mass_kg": 60000, "altitude_ft": -1, "mach": 0.78},  # negative altitude
        {"mass_kg": 60000, "altitude_ft": 35000, "mach": -0.1},  # non-positive mach
        {"mass_kg": 60000, "altitude_ft": 35000, "tas_kt": 0},  # non-positive tas
    ],
)
def test_state_validation_rejects_bad_input(kwargs):
    with pytest.raises(ValueError):
        PerformanceState(**kwargs)


# --- Interface contract via a test double ------------------------------------

class FakeModel(PerformanceModel):
    """Minimal in-memory backend proving the interface is backend-agnostic."""

    def supported_aircraft(self):
        return frozenset({"x1"})

    def performance(self, aircraft_type, state):
        if aircraft_type.lower() not in self.supported_aircraft():
            raise UnknownAircraftError(aircraft_type)
        # Fuel flow rises with mass so consumers can rely on monotonicity.
        return PerformancePoint(
            fuel_flow_kgs=0.5 + state.mass_kg * 1e-6,
            thrust_n=40000.0,
            drag_n=30000.0,
        )

    def estimate_phase(self, aircraft_type, phase, distance_nm, state):
        pt = self.performance(aircraft_type, state)
        time_s = distance_nm / (state.tas_kt or 450) * 3600.0
        return PhaseEstimate(fuel_kg=pt.fuel_flow_kgs * time_s, time_s=time_s)


def test_interface_point_query_returns_values():
    m = FakeModel()
    pt = m.performance("x1", PerformanceState(60000, 35000, tas_kt=450))
    assert isinstance(pt, PerformancePoint)
    assert pt.fuel_flow_kgs > 0 and pt.thrust_n > 0 and pt.drag_n > 0


def test_interface_convenience_fuel_flow():
    m = FakeModel()
    state = PerformanceState(60000, 35000, tas_kt=450)
    assert m.fuel_flow("x1", state) == m.performance("x1", state).fuel_flow_kgs


def test_interface_unknown_type_raises():
    with pytest.raises(UnknownAircraftError):
        FakeModel().performance("nope", PerformanceState(60000, 35000, tas_kt=450))


def test_interface_is_substitutable():
    # Any PerformanceModel works through the same calls — no backend specifics.
    def consumer(model: PerformanceModel) -> float:
        return model.fuel_flow("x1", PerformanceState(60000, 35000, tas_kt=450))

    assert consumer(FakeModel()) > 0


# --- Emissions ---------------------------------------------------------------

def test_co2_equals_fuel_times_index():
    assert co2_from_fuel(1000) == pytest.approx(1000 * CO2_EMISSION_INDEX)


def test_co2_scales_linearly():
    assert co2_from_fuel(2000) == pytest.approx(2 * co2_from_fuel(1000))


def test_co2_zero_for_zero_fuel():
    assert co2_from_fuel(0) == 0


def test_co2_rejects_negative_fuel():
    with pytest.raises(ValueError):
        co2_from_fuel(-1)


# --- Optional-dependency isolation -------------------------------------------

def test_import_does_not_require_openap():
    # The package imported successfully at module load, without the extra being
    # a hard requirement.
    import rhumb.performance  # noqa: F401


def test_constructing_openap_model_without_backend_errors_clearly(monkeypatch):
    # Simulate OpenAP not being installed: `import openap` then raises ImportError.
    monkeypatch.setitem(sys.modules, "openap", None)
    with pytest.raises(ImportError, match="rhumb\\[performance\\]"):
        OpenApPerformanceModel()
