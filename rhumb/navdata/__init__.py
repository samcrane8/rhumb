"""Route network: the pluggable navdata graph route-optimizer searches over.

A pure, dependency-free model (`Fix`, `Airway`, `RouteNetwork`) with free-route
support, a `NavdataSource` interface and in-memory default, and first-class
provenance/AIRAC/licence metadata. Concrete external-data adapters (OurAirports,
OpenAIP, licensed navdata) are separate sources behind `NavdataSource`. See
``openspec/specs/route-network`` for the contract.
"""

from __future__ import annotations

from .model import Airway, Fix, FixKind, FreeRouteRegion
from .network import RouteNetwork, Segment
from .provenance import AiracCycle, Provenance
from .source import InMemoryNavdataSource, LoadedNavdata, NavdataSource

__all__ = [
    "Fix",
    "FixKind",
    "Airway",
    "FreeRouteRegion",
    "RouteNetwork",
    "Segment",
    "Provenance",
    "AiracCycle",
    "NavdataSource",
    "InMemoryNavdataSource",
    "LoadedNavdata",
]
