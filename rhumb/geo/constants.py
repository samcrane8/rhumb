"""Geodesy constants and unit definitions for :mod:`rhumb.geo`.

The earth is modelled as a sphere with the WGS-84 mean radius. The radius lives
here (not inline) so an ellipsoidal backend can replace the model later without
touching call sites. See ``openspec/changes/geo-primitives/design.md``.
"""

# WGS-84 mean radius of the earth, in metres (IUGG mean radius R1).
EARTH_RADIUS_M: float = 6_371_008.8

# Length unit conversions, expressed in metres.
METERS_PER_NAUTICAL_MILE: float = 1_852.0
METERS_PER_KILOMETER: float = 1_000.0

EARTH_RADIUS_NM: float = EARTH_RADIUS_M / METERS_PER_NAUTICAL_MILE
