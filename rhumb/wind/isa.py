"""International Standard Atmosphere (ISA) — temperature and pressure-altitude.

Pure, dependency-free, reference-validated. Used for the calm-wind fallback and
for converting forecast pressure levels to altitude in the GRIB loader.
"""

from __future__ import annotations

# ISA constants.
_SEA_LEVEL_TEMP_C = 15.0
_LAPSE_C_PER_FT = 1.9812 / 1000.0  # 1.9812 degC per 1000 ft (6.5 degC/km)
_TROPOPAUSE_FT = 36089.0
_TROPOPAUSE_TEMP_C = _SEA_LEVEL_TEMP_C - _LAPSE_C_PER_FT * _TROPOPAUSE_FT  # ~ -56.5

_SEA_LEVEL_PRESSURE_HPA = 1013.25


def isa_temperature_c(altitude_ft: float) -> float:
    """ISA temperature (deg C) at a geopotential altitude in feet.

    Linear lapse through the troposphere; isothermal above the tropopause.
    """
    if altitude_ft <= _TROPOPAUSE_FT:
        return _SEA_LEVEL_TEMP_C - _LAPSE_C_PER_FT * altitude_ft
    return _TROPOPAUSE_TEMP_C


def pressure_altitude_ft(pressure_hpa: float) -> float:
    """Altitude in feet of a pressure level (hPa) under the ISA troposphere model."""
    if pressure_hpa <= 0:
        raise ValueError("pressure_hpa must be positive")
    return 145366.45 * (1.0 - (pressure_hpa / _SEA_LEVEL_PRESSURE_HPA) ** 0.190284)
