"""GRIB2 ingestion into a GriddedWindField (optional `wind` extra).

cfgrib/xarray (and the eccodes C library) are pulled in by the ``wind`` extra
(``pip install rhumb[wind]``). Importing this module never requires them; only
calling :func:`load_grib2` does.

This is an integration adapter over the optional dependency, so it is validated
by the wind-gated tests (tests/test_wind_grib.py) rather than unit coverage, and
is omitted from the coverage floor (see pyproject.toml).
"""

from __future__ import annotations

from typing import Any

from .grid import GriddedWindField
from .isa import pressure_altitude_ft

_INSTALL_HINT = (
    "GRIB2 support requires the 'wind' extra. "
    "Install it with: pip install 'rhumb[wind]'"
)

# Default cfgrib variable / coordinate names.
_U, _V, _T = "u", "v", "t"
_LAT, _LON, _LEVEL = "latitude", "longitude", "isobaricInhPa"
_KELVIN_TO_C = 273.15


def load_grib2(path: str) -> GriddedWindField:
    """Load a GRIB2 forecast file into a :class:`GriddedWindField`."""
    try:
        import xarray as xr
        import cfgrib  # noqa: F401 - ensure the cfgrib engine is available
    except ImportError as exc:
        raise ImportError(_INSTALL_HINT) from exc

    dataset = xr.open_dataset(path, engine="cfgrib")
    return grid_from_dataset(dataset)


def grid_from_dataset(dataset: Any) -> GriddedWindField:
    """Build a GriddedWindField from an xarray Dataset shaped like cfgrib output.

    Expects ``u``/``v`` wind components (m/s) and ``t`` temperature (Kelvin) on
    ``(isobaricInhPa, latitude, longitude)`` coordinates. Pressure levels are
    converted to altitude in feet; temperature to Celsius; wind to knots. Axes are
    reordered to strictly ascending for the interpolator.
    """
    lats = [float(x) for x in dataset[_LAT].values]
    lons = [float(x) for x in dataset[_LON].values]
    levels_hpa = [float(x) for x in dataset[_LEVEL].values]
    alts_ft = [pressure_altitude_ft(p) for p in levels_hpa]

    # dims order (level, lat, lon); m/s -> kt, K -> C.
    ms_to_kt = 1.0 / 0.514444
    u = (dataset[_U].values * ms_to_kt).tolist()
    v = (dataset[_V].values * ms_to_kt).tolist()
    t = (dataset[_T].values - _KELVIN_TO_C).tolist()

    lat_idx = _ascending_order(lats)
    lon_idx = _ascending_order(lons)
    alt_idx = _ascending_order(alts_ft)

    lats = [lats[i] for i in lat_idx]
    lons = [lons[i] for i in lon_idx]
    alts_ft = [alts_ft[i] for i in alt_idx]

    def reorder(arr):
        return [
            [[arr[a][la][lo] for lo in lon_idx] for la in lat_idx] for a in alt_idx
        ]

    return GriddedWindField(lats, lons, alts_ft, reorder(u), reorder(v), reorder(t))


def _ascending_order(values: list[float]) -> list[int]:
    return sorted(range(len(values)), key=lambda i: values[i])
