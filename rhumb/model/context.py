"""FlightContext: the planning inputs for a route."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from ._schema import SCHEMA_VERSION, SCHEMA_VERSION_KEY


@dataclass(frozen=True)
class FlightContext:
    """Planning inputs for optimizing a route.

    - ``aircraft_type``: ICAO type designator (e.g. "A320").
    - ``payload_kg``: payload mass in kilograms.
    - ``cruise_level_ft``: planned cruise altitude in feet.
    - ``cost_index``: trade of time vs. fuel (0 = min fuel, higher = faster).
    """

    aircraft_type: str
    payload_kg: float
    cruise_level_ft: float
    cost_index: float

    def to_dict(self) -> dict[str, Any]:
        return {
            SCHEMA_VERSION_KEY: SCHEMA_VERSION,
            "aircraft_type": self.aircraft_type,
            "payload_kg": self.payload_kg,
            "cruise_level_ft": self.cruise_level_ft,
            "cost_index": self.cost_index,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "FlightContext":
        return cls(
            aircraft_type=data["aircraft_type"],
            payload_kg=data["payload_kg"],
            cruise_level_ft=data["cruise_level_ft"],
            cost_index=data["cost_index"],
        )
