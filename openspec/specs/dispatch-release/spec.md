# dispatch-release Specification

## Purpose
TBD - created by archiving change dispatch-release. Update Purpose after archive.
## Requirements
### Requirement: ICAO field formatting
The system SHALL format the cruising speed as the letter N followed by the four-digit true airspeed
in knots, the cruising level as the letter F followed by the three-digit flight level derived from
the cruise altitude in feet, and an estimated elapsed time as a four-digit HHMM value.

#### Scenario: Speed formatting
- **WHEN** a cruising true airspeed of 450 knots is formatted
- **THEN** the result is "N0450"

#### Scenario: Level formatting
- **WHEN** a cruise altitude of 37000 feet is formatted as a cruising level
- **THEN** the result is "F370"

#### Scenario: Elapsed time formatting
- **WHEN** an elapsed time of 24120 seconds is formatted
- **THEN** the result is "0642"

### Requirement: ICAO field 15 route
The system SHALL render the ICAO field 15 route element as the formatted cruising speed and level
followed by the enroute fixes between the departure and destination aerodromes, and SHALL render a
direct routing when there are no enroute fixes.

#### Scenario: Route with enroute fixes
- **WHEN** field 15 is rendered for a route from EGLL through DOGAL to KJFK at 450 knots and FL370
- **THEN** the result begins with "N0450F370"
- **AND** it contains the enroute fix "DOGAL"
- **AND** it does not contain the destination aerodrome identifier as an enroute fix

#### Scenario: Direct route with no enroute fixes
- **WHEN** field 15 is rendered for a route whose only fixes are the departure and destination
- **THEN** the route element indicates a direct routing

### Requirement: ICAO flight plan message
The system SHALL assemble an ICAO flight plan message that includes the departure aerodrome with the
off-blocks time, the field 15 route element, the destination aerodrome with the total estimated
elapsed time, any alternate aerodromes, and a date-of-flight entry.

#### Scenario: Assembled message content
- **WHEN** an ICAO flight plan message is assembled for a flight from EGLL to KJFK with alternate KBOS
- **THEN** the message contains the departure aerodrome "EGLL" with its off-blocks time
- **AND** it contains the destination aerodrome "KJFK" with the total estimated elapsed time
- **AND** it contains the alternate aerodrome "KBOS"
- **AND** it contains a date-of-flight entry

#### Scenario: No alternate
- **WHEN** an ICAO flight plan message is assembled with no alternate aerodrome
- **THEN** the message contains the departure and destination aerodromes
- **AND** it does not list an alternate aerodrome

### Requirement: Operational flight plan summary
The system SHALL render a human-readable operational flight plan that includes the callsign, the
ordered route, the cruise speed and level, the total estimated time, the fuel breakdown from the
fuel plan, and the alternate aerodrome when one is provided.

#### Scenario: Summary content
- **WHEN** an operational flight plan is rendered for a flight with a computed fuel plan
- **THEN** it contains the callsign
- **AND** it contains the ordered route fixes
- **AND** it contains the block fuel figure from the fuel plan

#### Scenario: Alternate shown when present
- **WHEN** an operational flight plan is rendered with an alternate aerodrome
- **THEN** it names that alternate aerodrome

