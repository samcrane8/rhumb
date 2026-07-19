# route-optimizer Specification

## Purpose
TBD - created by archiving change route-optimizer. Update Purpose after archive.
## Requirements
### Requirement: Segment evaluation under wind and performance
The system SHALL evaluate a network segment flown at a cruise state by computing the ground
speed as the cruise true airspeed adjusted by the along-track wind component, the elapsed time as
the great-circle distance divided by the ground speed, and the fuel burned as the performance
model's fuel flow multiplied by that time, flooring the ground speed at a small positive value so
an extreme headwind cannot produce a non-positive or infinite time.

#### Scenario: Tailwind shortens time versus calm
- **WHEN** a segment is evaluated with a tailwind and again with calm air, all else equal
- **THEN** the tailwind case yields a shorter elapsed time and less fuel burned

#### Scenario: Headwind lengthens time versus calm
- **WHEN** a segment is evaluated with a headwind and again with calm air, all else equal
- **THEN** the headwind case yields a longer elapsed time and more fuel burned

#### Scenario: Extreme headwind does not break the evaluation
- **WHEN** a segment is evaluated with a headwind stronger than the cruise true airspeed
- **THEN** the elapsed time is finite and positive

### Requirement: Pluggable optimization objective
The system SHALL represent the optimization objective as a function from a segment's metrics to a
non-negative scalar cost, and SHALL provide built-in objectives for minimum fuel, minimum time,
and minimum cost, where minimum cost combines fuel with a cost-index weighting of time.

#### Scenario: Minimum-fuel objective scores by fuel
- **WHEN** two segments with different fuel burns but equal time are scored by the minimum-fuel objective
- **THEN** the segment with less fuel receives the lower cost

#### Scenario: Minimum-time objective scores by time
- **WHEN** two segments with different times but equal fuel are scored by the minimum-time objective
- **THEN** the segment with less time receives the lower cost

#### Scenario: Cost index trades time against fuel
- **WHEN** the minimum-cost objective is evaluated with a higher cost index
- **THEN** the time component contributes more to the cost than at a lower cost index

### Requirement: Minimum-cost lateral routing
The system SHALL find the minimum-objective-cost path from an origin fix to a destination fix
through the route network, and SHALL raise a clear error when no path connects them.

#### Scenario: Optimal path over a network
- **WHEN** the optimizer routes from an origin fix to a destination fix in a connected network
- **THEN** it returns an ordered sequence of fixes beginning at the origin and ending at the destination

#### Scenario: A lower-cost alternative is preferred
- **WHEN** two disjoint routes connect origin and destination and one has a strictly lower total objective cost
- **THEN** the optimizer returns the lower-cost route

#### Scenario: No path raises a clear error
- **WHEN** the optimizer routes between two fixes with no connecting path
- **THEN** the system raises a clear error indicating no route was found

### Requirement: Wind influences the chosen route
The system SHALL let winds affect route selection, such that changing the wind field can change
which route minimizes the objective.

#### Scenario: Wind changes the optimal route
- **WHEN** two alternative routes connect origin and destination and the wind field favours one, then the other
- **THEN** the optimizer's chosen route changes accordingly

### Requirement: Optimized result and 4D trajectory
The system SHALL return, for an optimized route, the ordered fixes, the total fuel and total time,
a per-leg breakdown of fuel and time, and a four-dimensional trajectory whose points carry the
fix positions at the cruise altitude with timestamps accumulated from a given departure time.

#### Scenario: Totals equal the sum of legs
- **WHEN** an optimized route is returned
- **THEN** the total fuel equals the sum of the per-leg fuel and the total time equals the sum of the per-leg time

#### Scenario: Trajectory timestamps accumulate from departure
- **WHEN** the four-dimensional trajectory is produced from a departure time
- **THEN** the first point's time equals the departure time
- **AND** each subsequent point's time is later by that leg's elapsed time

