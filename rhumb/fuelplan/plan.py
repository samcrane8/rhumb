"""FuelPlan and the plan_fuel computation."""

from __future__ import annotations

from dataclasses import dataclass

from .policy import FuelPolicy

_SECONDS_PER_MINUTE = 60.0


@dataclass(frozen=True)
class FuelPlan:
    """A fuel breakdown; the block total is the sum of the six components."""

    taxi_kg: float
    trip_kg: float
    contingency_kg: float
    alternate_kg: float
    final_reserve_kg: float
    extra_kg: float

    @property
    def block_kg(self) -> float:
        """Total block fuel: the sum of all components."""
        return (
            self.taxi_kg
            + self.trip_kg
            + self.contingency_kg
            + self.alternate_kg
            + self.final_reserve_kg
            + self.extra_kg
        )

    @property
    def takeoff_kg(self) -> float:
        """Fuel on board at takeoff: block minus taxi (burned before takeoff)."""
        return self.block_kg - self.taxi_kg

    @property
    def minimum_block_kg(self) -> float:
        """Minimum required block: block minus discretionary extra fuel."""
        return self.block_kg - self.extra_kg


def plan_fuel(
    trip_fuel_kg: float,
    alternate_fuel_kg: float,
    holding_fuel_flow_kgs: float,
    policy: FuelPolicy,
) -> FuelPlan:
    """Build a :class:`FuelPlan` from trip/alternate fuel and a holding fuel flow.

    Contingency is the greater of ``contingency_fraction`` of trip fuel and a
    time-based floor (holding flow over ``contingency_min_minutes``). Final
    reserve is the holding flow over ``final_reserve_minutes``.
    """
    for name, value in (
        ("trip_fuel_kg", trip_fuel_kg),
        ("alternate_fuel_kg", alternate_fuel_kg),
        ("holding_fuel_flow_kgs", holding_fuel_flow_kgs),
    ):
        if value < 0:
            raise ValueError(f"{name} must be non-negative")

    contingency_pct = policy.contingency_fraction * trip_fuel_kg
    contingency_time = (
        holding_fuel_flow_kgs * policy.contingency_min_minutes * _SECONDS_PER_MINUTE
    )
    contingency = max(contingency_pct, contingency_time)

    final_reserve = (
        holding_fuel_flow_kgs * policy.final_reserve_minutes * _SECONDS_PER_MINUTE
    )

    return FuelPlan(
        taxi_kg=policy.taxi_fuel_kg,
        trip_kg=trip_fuel_kg,
        contingency_kg=contingency,
        alternate_kg=alternate_fuel_kg,
        final_reserve_kg=final_reserve,
        extra_kg=policy.extra_fuel_kg,
    )
