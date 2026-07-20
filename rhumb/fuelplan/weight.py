"""Takeoff-weight and payload feasibility checks."""

from __future__ import annotations


def takeoff_weight_kg(oew_kg: float, payload_kg: float, takeoff_fuel_kg: float) -> float:
    """Takeoff weight: operating empty weight + payload + takeoff fuel."""
    for name, value in (
        ("oew_kg", oew_kg),
        ("payload_kg", payload_kg),
        ("takeoff_fuel_kg", takeoff_fuel_kg),
    ):
        if value < 0:
            raise ValueError(f"{name} must be non-negative")
    return oew_kg + payload_kg + takeoff_fuel_kg


def is_takeoff_feasible(
    oew_kg: float, payload_kg: float, takeoff_fuel_kg: float, mtow_kg: float
) -> bool:
    """Whether the takeoff weight is at most the maximum takeoff weight."""
    return takeoff_weight_kg(oew_kg, payload_kg, takeoff_fuel_kg) <= mtow_kg


def max_payload_kg(mtow_kg: float, oew_kg: float, takeoff_fuel_kg: float) -> float:
    """Maximum payload: MTOW minus operating empty weight and takeoff fuel.

    May be negative, indicating the fuel load alone already exceeds MTOW.
    """
    return mtow_kg - oew_kg - takeoff_fuel_kg
