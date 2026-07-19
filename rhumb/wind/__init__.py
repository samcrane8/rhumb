"""Wind and temperature fields for routing.

A backend-agnostic :class:`WindField` interface with a dependency-free ISA
atmosphere, a calm-wind fallback, pure-Python gridded interpolation, and
track-relative wind components. GRIB2 ingestion lives behind the optional
``wind`` extra; importing this package never requires it. See
``openspec/specs/wind-model`` for the contract.
"""

from __future__ import annotations

from .base import WindField
from .calm import CalmWindField
from .components import track_components
from .grib import grid_from_dataset, load_grib2
from .grid import GriddedWindField
from .isa import isa_temperature_c, pressure_altitude_ft
from .sample import WindSample

__all__ = [
    "WindField",
    "WindSample",
    "CalmWindField",
    "GriddedWindField",
    "track_components",
    "isa_temperature_c",
    "pressure_altitude_ft",
    "load_grib2",
    "grid_from_dataset",
]
