"""Operational flight plan (OFP): a human-readable dispatch summary."""

from __future__ import annotations

from .format import format_eet, format_level, format_speed
from .request import DispatchRequest


def to_ofp(request: DispatchRequest) -> str:
    """Render a human-readable operational flight plan summary."""
    route_ids = [fix.identifier for fix in request.route.fixes]
    total_distance_nm = sum(leg.distance.nm for leg in request.route.legs)
    cruise = f"{format_level(request.cruise_level_ft)} {format_speed(request.cruise_tas_kt)}"
    alternate = ", ".join(request.alternates) if request.alternates else "none"
    fp = request.fuel_plan

    lines = [
        "OPERATIONAL FLIGHT PLAN",
        f"Callsign  : {request.callsign}    Aircraft : {request.aircraft_type}/{request.wake_category}",
        f"Route     : {' -> '.join(route_ids)}",
        f"Distance  : {total_distance_nm:.0f} nm",
        f"Cruise    : {cruise}",
        f"EET       : {format_eet(request.route.total_time_s)}",
        f"Alternate : {alternate}",
        "--- Fuel (kg) ---",
        f"  Taxi          : {fp.taxi_kg:8.0f}",
        f"  Trip          : {fp.trip_kg:8.0f}",
        f"  Contingency   : {fp.contingency_kg:8.0f}",
        f"  Alternate     : {fp.alternate_kg:8.0f}",
        f"  Final reserve : {fp.final_reserve_kg:8.0f}",
        f"  Extra         : {fp.extra_kg:8.0f}",
        f"  Block         : {fp.block_kg:8.0f}",
        f"  Takeoff       : {fp.takeoff_kg:8.0f}",
    ]
    return "\n".join(lines)
