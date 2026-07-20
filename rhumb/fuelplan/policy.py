"""FuelPolicy: the configurable rules for building a fuel plan."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class FuelPolicy:
    """Configurable fuel-policy parameters.

    Defaults follow common ICAO/EASA-style practice (5% contingency, 30-minute
    final reserve); this is a sensible default, not a certified calculation.

    - ``taxi_fuel_kg``: fuel burned on the ground before takeoff.
    - ``contingency_fraction``: contingency as a fraction of trip fuel (0..1).
    - ``contingency_min_minutes``: time-based contingency floor (holding minutes);
      the effective contingency is the greater of the two.
    - ``final_reserve_minutes``: final-reserve holding time.
    - ``extra_fuel_kg``: discretionary additional fuel.
    """

    taxi_fuel_kg: float = 0.0
    contingency_fraction: float = 0.05
    contingency_min_minutes: float = 0.0
    final_reserve_minutes: float = 30.0
    extra_fuel_kg: float = 0.0

    def __post_init__(self) -> None:
        if not 0.0 <= self.contingency_fraction <= 1.0:
            raise ValueError("contingency_fraction must be within [0, 1]")
        for name in (
            "taxi_fuel_kg",
            "contingency_min_minutes",
            "final_reserve_minutes",
            "extra_fuel_kg",
        ):
            if getattr(self, name) < 0:
                raise ValueError(f"{name} must be non-negative")
