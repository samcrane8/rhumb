"""DispatchRequest: the inputs to the dispatch renderers."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime

from ..fuelplan import FuelPlan
from ..optimizer import OptimizedRoute


@dataclass(frozen=True)
class DispatchRequest:
    """Everything needed to render an ICAO FPL and an operational flight plan.

    Pass-through operational inputs plus the computed `OptimizedRoute` and
    `FuelPlan`. The renderers format these; they never recompute. The route's
    first and last fixes are assumed to be at the departure and destination
    aerodromes; the aerodrome fields are given explicitly regardless.
    """

    callsign: str
    aircraft_type: str
    wake_category: str
    equipment: str
    departure: str
    destination: str
    eobt: datetime
    cruise_tas_kt: float
    cruise_level_ft: float
    route: OptimizedRoute
    fuel_plan: FuelPlan
    flight_rules: str = "I"
    flight_type: str = "S"
    alternates: tuple[str, ...] = field(default_factory=tuple)
