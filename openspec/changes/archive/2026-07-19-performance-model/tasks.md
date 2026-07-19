## 1. Package & packaging setup

- [x] 1.1 Create the `rhumb/performance/` package with a public `__init__` (safe to import without OpenAP)
- [x] 1.2 Add the `performance` optional extra to `pyproject.toml` (`openap`), keeping the core dependency-free

## 2. Interface & value types

- [x] 2.1 Define `PerformanceState` (mass_kg, altitude_ft, speed as Mach or TAS with normalization)
- [x] 2.2 Define the `PerformanceModel` interface (ABC/Protocol): `fuel_flow`, `thrust`, `drag`, `supported_aircraft`
- [x] 2.3 Define result types / units (kg/s, newtons) and boundary conversions (feet/knots)

## 3. Emissions

- [x] 3.1 Implement CO2 emissions from fuel mass via a fixed emission index (backend-independent)

## 4. OpenAP backend

- [x] 4.1 Implement `OpenApPerformanceModel` with lazy OpenAP import and a clear "install rhumb[performance]" error
- [x] 4.2 Map OpenAP `FuelFlow`/`Thrust`/`Drag` into the interface; implement `supported_aircraft` and unknown-type errors
- [x] 4.3 Implement per-phase (climb/cruise/descent) fuel-and-time estimates

## 5. Tests & validation

- [x] 5.1 Write interface-level and CO2 tests that run without OpenAP installed (cover every backend-independent scenario)
- [x] 5.2 Add OpenAP-backed tests marked to skip when OpenAP is absent (fuel-flow positivity, mass monotonicity, per-phase, unknown-type error)
- [x] 5.3 Verify import-without-backend succeeds and construct-without-backend raises a clear error
- [x] 5.4 Ensure `pytest` passes the 90% coverage gate without requiring the optional extra
- [x] 5.5 Run `openspec validate performance-model` and confirm the change passes
