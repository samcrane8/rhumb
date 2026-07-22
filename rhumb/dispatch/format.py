"""ICAO Doc 4444 field formatting: cruising speed, level, and elapsed time."""

from __future__ import annotations


def format_speed(tas_kt: float) -> str:
    """Cruising speed as ``N`` + four-digit true airspeed in knots (e.g. N0450)."""
    return f"N{round(tas_kt):04d}"


def format_level(altitude_ft: float) -> str:
    """Cruising level as ``F`` + three-digit flight level (e.g. F370)."""
    return f"F{round(altitude_ft / 100):03d}"


def format_eet(seconds: float) -> str:
    """Elapsed time as four-digit HHMM (e.g. 24120 s -> "0642")."""
    minutes = int(round(seconds / 60.0))
    return f"{minutes // 60:02d}{minutes % 60:02d}"
