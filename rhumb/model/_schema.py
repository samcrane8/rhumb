"""Serialization schema version for the flightplan model.

Bump when the serialized shape of any model type changes so persisted plans can
be migrated rather than silently misread.
"""

SCHEMA_VERSION = 1
SCHEMA_VERSION_KEY = "schema_version"
