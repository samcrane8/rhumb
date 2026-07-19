# performance-model Specification

## Purpose
TBD - created by archiving change performance-model. Update Purpose after archive.
## Requirements
### Requirement: Performance model interface
The system SHALL define a backend-agnostic performance-model interface that, given an aircraft
type and a performance state (mass, altitude, and speed), returns fuel flow, thrust, and drag,
so that consumers can depend on the interface without knowing which backend computes the values.

#### Scenario: Point query returns performance values
- **WHEN** a performance model is queried with an aircraft type and a performance state (mass, altitude, speed)
- **THEN** it returns a fuel flow in kilograms per second, a thrust in newtons, and a drag in newtons

#### Scenario: Alternate backend satisfies the same interface
- **WHEN** a different backend implementation of the performance-model interface is substituted
- **THEN** consumers querying through the interface obtain results without code changes

### Requirement: Supported aircraft types
The system SHALL expose the set of aircraft types the active backend supports, and SHALL raise
a clear error when queried with an unsupported aircraft type.

#### Scenario: Supported types are queryable
- **WHEN** the set of supported aircraft types is requested
- **THEN** the system returns a non-empty collection of aircraft type identifiers

#### Scenario: Unknown aircraft type rejected
- **WHEN** the performance model is queried with an aircraft type that is not supported
- **THEN** the system raises a clear error naming the unsupported type

### Requirement: Cruise fuel flow behaviour
The system SHALL compute cruise fuel flow that is strictly positive and that does not decrease
as aircraft mass increases at a fixed altitude and speed.

#### Scenario: Fuel flow is positive
- **WHEN** cruise fuel flow is computed for a supported aircraft at a representative mass, altitude, and speed
- **THEN** the returned fuel flow is greater than zero

#### Scenario: Heavier aircraft burns at least as much fuel
- **WHEN** cruise fuel flow is computed for the same aircraft, altitude, and speed at a higher mass and a lower mass
- **THEN** the fuel flow at the higher mass is greater than or equal to the fuel flow at the lower mass

### Requirement: Per-phase fuel and time estimates
The system SHALL estimate the fuel burned and time elapsed for a climb, cruise, or descent
segment, returning non-negative fuel and time.

#### Scenario: Cruise segment estimate
- **WHEN** a cruise segment is estimated over a given distance at a given altitude and speed for a supported aircraft
- **THEN** the system returns a fuel burn in kilograms and a time in seconds, both non-negative

#### Scenario: Longer cruise burns more fuel
- **WHEN** two cruise segments differing only in distance are estimated for the same aircraft
- **THEN** the longer segment's fuel burn is greater than or equal to the shorter segment's

### Requirement: Emissions from fuel burn
The system SHALL compute carbon dioxide emissions from a fuel mass using a fixed emission
index, independent of the optional performance backend, such that emissions scale linearly
with fuel burned.

#### Scenario: CO2 scales with fuel
- **WHEN** carbon dioxide emissions are computed for a given fuel mass in kilograms
- **THEN** the result equals that fuel mass multiplied by the carbon dioxide emission index
- **AND** doubling the fuel mass doubles the computed carbon dioxide

### Requirement: Optional backend dependency isolation
The system SHALL allow importing the performance package without the optional performance
backend installed, and SHALL raise a clear, actionable error only when a backend-requiring
model is actually constructed.

#### Scenario: Import does not require the optional backend
- **WHEN** the performance package is imported in an environment without the optional backend installed
- **THEN** the import succeeds

#### Scenario: Constructing the backend model without it installed fails clearly
- **WHEN** the backend-backed performance model is constructed in an environment without the optional backend installed
- **THEN** the system raises a clear error instructing the user to install the optional dependency

