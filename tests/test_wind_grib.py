"""GRIB2-ingestion tests (optional `wind` extra).

The dataset->grid mapping is validated with a synthetic xarray Dataset shaped
like cfgrib output — this needs only xarray, so it runs wherever the extra is
installed. The end-to-end file open additionally needs the eccodes C library
(cfgrib), and is skipped where that is unavailable.
"""

import pytest

xr = pytest.importorskip("xarray")

import numpy as np  # noqa: E402

from rhumb.geo import Coordinate  # noqa: E402
from rhumb.wind import grid_from_dataset, pressure_altitude_ft  # noqa: E402


def _synthetic_dataset():
    # Latitudes descending and levels not altitude-ascending, to exercise reordering.
    levels_hpa = [500.0, 850.0]
    lats = [50.0, 40.0]
    lons = [-70.0, -60.0]
    # Distinct values per (level, lat, lon) so mapping is checkable. Wind in m/s,
    # temperature in Kelvin (cfgrib conventions).
    u = np.array(
        [[[10.0, 11.0], [12.0, 13.0]], [[20.0, 21.0], [22.0, 23.0]]]
    )  # m/s
    v = np.array(
        [[[-5.0, -4.0], [-3.0, -2.0]], [[1.0, 2.0], [3.0, 4.0]]]
    )  # m/s
    t = np.array(
        [[[233.15, 234.15], [235.15, 236.15]], [[273.15, 274.15], [275.15, 276.15]]]
    )  # K
    dims = ("isobaricInhPa", "latitude", "longitude")
    coords = {"isobaricInhPa": levels_hpa, "latitude": lats, "longitude": lons}
    return xr.Dataset(
        {"u": (dims, u), "v": (dims, v), "t": (dims, t)}, coords=coords
    )


def test_grid_from_dataset_maps_units_and_reorders():
    field = grid_from_dataset(_synthetic_dataset())

    ms_to_kt = 1.0 / 0.514444
    # Node at level 850 hPa, lat 40, lon -70 → u=22 m/s, v=3 m/s, t=275.15 K.
    alt_850 = pressure_altitude_ft(850.0)
    s = field.sample(Coordinate(40.0, -70.0), alt_850)
    assert s.u_kt == pytest.approx(22.0 * ms_to_kt, rel=1e-6)
    assert s.v_kt == pytest.approx(3.0 * ms_to_kt, rel=1e-6)
    assert s.temperature_c == pytest.approx(2.0, abs=1e-6)  # 275.15 K - 273.15


def test_grid_from_dataset_level_to_altitude():
    field = grid_from_dataset(_synthetic_dataset())
    # 500 hPa is higher (colder, ~233 K node) than 850 hPa; sampling at the 500
    # hPa altitude should return the 500 hPa node values.
    alt_500 = pressure_altitude_ft(500.0)
    s = field.sample(Coordinate(40.0, -70.0), alt_500)
    assert s.temperature_c == pytest.approx(235.15 - 273.15, abs=1e-6)


def test_load_grib2_requires_eccodes_or_skips():
    # Only meaningful when cfgrib is fully importable. cfgrib raises RuntimeError
    # (not ImportError) when the eccodes C library is absent, so importorskip
    # cannot catch it — skip on any import failure.
    try:
        import cfgrib  # noqa: F401
    except Exception as exc:  # pragma: no cover - environment-dependent
        pytest.skip(f"cfgrib/eccodes unavailable: {exc}")
    from rhumb.wind import load_grib2

    # A missing file should raise (a filesystem/engine error), not silently pass.
    with pytest.raises(Exception):
        load_grib2("definitely-not-a-real-file.grib2")
