"""Dispatch release: render an optimized route + fuel plan into standard artifacts.

An ICAO flight plan (FPL) message and a human-readable operational flight plan
(OFP), plus the ICAO Doc 4444 field formatters. Pure, dependency-free rendering
over `route-optimizer` and `fuel-planning` outputs. See
``openspec/specs/dispatch-release``.
"""

from __future__ import annotations

from .format import format_eet, format_level, format_speed
from .fpl import field15_route, to_icao_fpl
from .ofp import to_ofp
from .request import DispatchRequest

__all__ = [
    "DispatchRequest",
    "format_speed",
    "format_level",
    "format_eet",
    "field15_route",
    "to_icao_fpl",
    "to_ofp",
]
