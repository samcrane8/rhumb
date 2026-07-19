# route-network Specification

## Purpose
TBD - created by archiving change route-network. Update Purpose after archive.
## Requirements
### Requirement: Navigation fix
The system SHALL provide a fix type representing a navigation point with a unique identifier, a
WGS-84 position, and a kind (waypoint, navaid, or airport).

#### Scenario: Fix exposes identifier, position, and kind
- **WHEN** a fix is created with identifier "KENil", a position, and the waypoint kind
- **THEN** the fix exposes that identifier, position, and kind

### Requirement: Airway
The system SHALL provide an airway type with a name and an ordered sequence of two or more fix
identifiers, and SHALL reject an airway with fewer than two fixes.

#### Scenario: Airway retains its ordered fixes
- **WHEN** an airway "J80" is created over the ordered fixes A, B, C
- **THEN** the airway exposes the name "J80" and the ordered fixes A, B, C

#### Scenario: Airway with a single fix is rejected
- **WHEN** an airway is created with a single fix
- **THEN** the system raises a validation error and does not construct the airway

### Requirement: Route network graph
The system SHALL build a route network from a set of fixes and airways that resolves a fix by
identifier, exposes the neighbours of a fix together with the connecting airway and the
great-circle distance to each neighbour, and SHALL reject construction when an airway references
a fix identifier not present in the fix set.

#### Scenario: Neighbours along an airway
- **WHEN** the neighbours of fix B are requested in a network whose airway J80 connects A, B, C
- **THEN** the neighbours include A and C
- **AND** each neighbour entry reports airway "J80" and the great-circle distance to that fix

#### Scenario: Airway segments are bidirectional
- **WHEN** the neighbours of fix A are requested in a network whose airway connects A, B, C
- **THEN** the neighbours include B

#### Scenario: Fix resolution by identifier
- **WHEN** a fix is looked up by its identifier
- **THEN** the network returns the corresponding fix

#### Scenario: Airway referencing an unknown fix is rejected
- **WHEN** a network is built with an airway that references a fix identifier not in the fix set
- **THEN** the system raises an error identifying the missing fix

### Requirement: Free-route airspace
The system SHALL support free-route regions in which every pair of member fixes is directly
connectable, exposing such direct connections as neighbour segments with no associated airway, in
addition to any airway segments.

#### Scenario: Direct connectivity within a free-route region
- **WHEN** the neighbours of a fix are requested in a network with a free-route region containing that fix and another fix not on any shared airway
- **THEN** the neighbours include the other member fix
- **AND** that neighbour segment reports no associated airway

### Requirement: Pluggable navdata source
The system SHALL define a navdata-source interface that produces a route network together with its
metadata, and SHALL provide an in-memory source built from explicit fixes and airways, so that
consumers depend on the interface rather than on any specific dataset.

#### Scenario: In-memory source produces a network
- **WHEN** an in-memory navdata source built from given fixes and airways is loaded
- **THEN** it returns a route network containing those fixes and airways

#### Scenario: Alternate source satisfies the same interface
- **WHEN** a different navdata-source implementation is substituted
- **THEN** consumers loading through the interface obtain a route network without code changes

### Requirement: Provenance and AIRAC validity
The system SHALL attach to every navdata source and network a provenance record including its
source identifier and data licence, and an AIRAC cycle with effective and expiry dates, and SHALL
report whether the data is valid for a given date.

#### Scenario: Provenance carries source and licence
- **WHEN** a navdata source's provenance is inspected
- **THEN** it reports a source identifier and a data licence

#### Scenario: AIRAC validity within the cycle
- **WHEN** validity is checked for a date within the AIRAC cycle's effective and expiry dates
- **THEN** the data is reported valid

#### Scenario: AIRAC validity outside the cycle
- **WHEN** validity is checked for a date after the AIRAC cycle's expiry date
- **THEN** the data is reported not valid

