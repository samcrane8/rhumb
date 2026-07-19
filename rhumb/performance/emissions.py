"""Emissions from fuel burn — backend-independent.

CO2 from jet-fuel combustion is a fixed stoichiometric ratio, so the headline
carbon number needs no optional performance backend.
"""

from __future__ import annotations

# Kilograms of CO2 produced per kilogram of jet fuel burned (complete combustion).
# Widely used constant (ICAO / EEA): ~3.16 kg CO2 per kg fuel.
CO2_EMISSION_INDEX: float = 3.16


def co2_from_fuel(fuel_kg: float) -> float:
    """Carbon dioxide (kg) produced by burning ``fuel_kg`` of jet fuel."""
    if fuel_kg < 0:
        raise ValueError("fuel_kg must be non-negative")
    return fuel_kg * CO2_EMISSION_INDEX
