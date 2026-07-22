"""ICAO flight plan (FPL) message assembly."""

from __future__ import annotations

from .format import format_eet, format_level, format_speed
from .request import DispatchRequest


def field15_route(request: DispatchRequest) -> str:
    """The ICAO field 15 route element: speed + level, then enroute fixes.

    Enroute fixes are the route fixes between the departure and destination
    (``route.fixes[1:-1]``), each preceded by ``DCT`` (direct). With no enroute
    fixes, the element is a single ``DCT``.
    """
    speed_level = format_speed(request.cruise_tas_kt) + format_level(request.cruise_level_ft)
    enroute = [fix.identifier for fix in request.route.fixes[1:-1]]

    tokens: list[str] = []
    for fix_id in enroute:
        tokens.extend(("DCT", fix_id))
    if not tokens:
        tokens = ["DCT"]

    return f"{speed_level} {' '.join(tokens)}"


def to_icao_fpl(request: DispatchRequest) -> str:
    """Assemble a parenthesised ICAO FPL message (Doc 4444 fields 7-9,10,13,15,16,18)."""
    field9 = f"{request.aircraft_type}/{request.wake_category}"
    departure = f"{request.departure}{request.eobt.strftime('%H%M')}"
    eet = format_eet(request.route.total_time_s)
    destination = f"{request.destination}{eet}"
    if request.alternates:
        destination = f"{destination} {' '.join(request.alternates)}"
    dof = request.eobt.strftime("%y%m%d")

    lines = [
        f"(FPL-{request.callsign}-{request.flight_rules}{request.flight_type}",
        f"-{field9}-{request.equipment}",
        f"-{departure}",
        f"-{field15_route(request)}",
        f"-{destination}",
        f"-DOF/{dof})",
    ]
    return "\n".join(lines)
