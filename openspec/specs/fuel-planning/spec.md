# fuel-planning Specification

## Purpose
TBD - created by archiving change fuel-planning. Update Purpose after archive.
## Requirements
### Requirement: Fuel breakdown and totals
The system SHALL compute a fuel plan comprising taxi, trip, contingency, alternate, final-reserve,
and extra fuel, where the block fuel equals the sum of all six components, the takeoff fuel equals
the block fuel minus the taxi fuel, and the minimum block fuel equals the block fuel minus the extra
fuel.

#### Scenario: Block fuel is the sum of components
- **WHEN** a fuel plan is computed from a trip, an alternate, and a policy
- **THEN** the block fuel equals the sum of the taxi, trip, contingency, alternate, final-reserve, and extra fuel

#### Scenario: Takeoff fuel excludes taxi
- **WHEN** a fuel plan is computed
- **THEN** the takeoff fuel equals the block fuel minus the taxi fuel

#### Scenario: Minimum block excludes discretionary extra
- **WHEN** a fuel plan is computed with a non-zero extra fuel
- **THEN** the minimum block fuel equals the block fuel minus the extra fuel

### Requirement: Contingency fuel policy
The system SHALL compute contingency fuel as the greater of a configured fraction of the trip fuel
and a configured time-based minimum (the holding fuel flow multiplied by the minimum contingency
time), and SHALL reject a contingency fraction outside the range 0 to 1.

#### Scenario: Percentage of trip fuel
- **WHEN** the time-based minimum is zero and the policy sets contingency to 5 percent of trip fuel
- **THEN** the contingency fuel equals 5 percent of the trip fuel

#### Scenario: Time-based minimum dominates
- **WHEN** the time-based contingency minimum exceeds the percentage of trip fuel
- **THEN** the contingency fuel equals the time-based minimum

#### Scenario: Invalid contingency fraction rejected
- **WHEN** a fuel policy is created with a contingency fraction greater than 1
- **THEN** the system raises a validation error

### Requirement: Final reserve fuel
The system SHALL compute final-reserve fuel as the holding fuel flow multiplied by the configured
final-reserve time.

#### Scenario: Final reserve from holding flow and time
- **WHEN** a fuel plan is computed with a 30-minute final reserve and a given holding fuel flow
- **THEN** the final-reserve fuel equals the holding fuel flow multiplied by 30 minutes

### Requirement: Alternate fuel
The system SHALL include alternate fuel equal to the supplied diversion fuel when an alternate is
provided, and zero alternate fuel when none is provided.

#### Scenario: Alternate fuel included
- **WHEN** a fuel plan is computed with a diversion fuel figure for an alternate
- **THEN** the alternate fuel equals that diversion figure

#### Scenario: No alternate
- **WHEN** a fuel plan is computed with no alternate
- **THEN** the alternate fuel is zero

### Requirement: Takeoff weight and payload feasibility
The system SHALL compute the takeoff weight as the sum of the operating empty weight, the payload,
and the takeoff fuel, SHALL report the takeoff as feasible when that weight does not exceed the
maximum takeoff weight, and SHALL compute the maximum payload as the maximum takeoff weight minus
the operating empty weight and the takeoff fuel.

#### Scenario: Feasible takeoff weight
- **WHEN** the takeoff weight of operating empty weight plus payload plus takeoff fuel is at most the maximum takeoff weight
- **THEN** the takeoff is reported feasible

#### Scenario: Overweight takeoff is infeasible
- **WHEN** the takeoff weight exceeds the maximum takeoff weight
- **THEN** the takeoff is reported infeasible

#### Scenario: Maximum payload from weight limits
- **WHEN** the maximum payload is requested for a given operating empty weight, takeoff fuel, and maximum takeoff weight
- **THEN** it equals the maximum takeoff weight minus the operating empty weight and the takeoff fuel

