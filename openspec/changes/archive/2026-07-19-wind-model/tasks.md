## 1. Package & packaging setup

- [x] 1.1 Create the `rhumb/wind/` package with a public `__init__` (safe to import without the GRIB extra)
- [x] 1.2 Add the `wind` optional extra to `pyproject.toml` (`cfgrib`, `xarray`), keeping the core dependency-free
- [x] 1.3 Omit the GRIB loader module from the coverage floor (validated by wind-gated tests)

## 2. Interface, sample type & ISA

- [x] 2.1 Define `WindSample` (u/v wind components in knots, temperature in Celsius)
- [x] 2.2 Define the `WindField` interface: `sample(position, altitude_ft) -> WindSample`
- [x] 2.3 Implement ISA standard atmosphere temperature vs altitude (troposphere lapse + isothermal above tropopause)

## 3. Concrete fields

- [x] 3.1 Implement `CalmWindField` (zero wind, ISA temperature)
- [x] 3.2 Implement `GriddedWindField` with pure-Python trilinear interpolation (exact at nodes, clamp out-of-bounds)

## 4. Track-relative components

- [x] 4.1 Implement head/tail (along-track) and cross-wind decomposition from a `WindSample` and a track bearing

## 5. GRIB2 ingestion (optional extra)

- [x] 5.1 Implement `load_grib2(path) -> GriddedWindField` with lazy cfgrib/xarray import and a clear "install rhumb[wind]" error
- [x] 5.2 Map GRIB2 u/v/temperature fields and levels into a `GriddedWindField` (levels as altitude in feet)

## 6. Tests & validation

- [x] 6.1 Write core tests (run without the extra): ISA reference values, calm field, gridded interpolation (node/interior/out-of-bounds), track components
- [x] 6.2 Add wind-gated tests (skip without the extra) for GRIB2 loading into a gridded field
- [x] 6.3 Verify import-without-extra succeeds and GRIB2 loading without the extra raises a clear error
- [x] 6.4 Ensure `pytest` passes the 90% coverage gate without requiring the optional extra
- [x] 6.5 Run `openspec validate wind-model` and confirm the change passes
