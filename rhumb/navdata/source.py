"""The pluggable navdata-source interface and an in-memory default."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Iterable

from .model import Airway, Fix, FreeRouteRegion
from .network import RouteNetwork
from .provenance import AiracCycle, Provenance


@dataclass(frozen=True)
class LoadedNavdata:
    """A route network together with its provenance and AIRAC validity."""

    network: RouteNetwork
    provenance: Provenance
    airac: AiracCycle


class NavdataSource(ABC):
    """Interface every navdata source implements.

    Consumers depend on this abstraction — a bundled CC0 default, a user-supplied
    OpenAIP adapter, or a licensed feed all satisfy the same contract, and each
    reports its own provenance/licence and AIRAC validity.
    """

    @abstractmethod
    def load(self) -> LoadedNavdata:
        """Produce the route network and its metadata."""


class InMemoryNavdataSource(NavdataSource):
    """A navdata source built from explicit fixes, airways, and regions.

    The always-available default: used for tests, small datasets, and as the
    reference implementation of the interface.
    """

    def __init__(
        self,
        fixes: Iterable[Fix],
        airways: Iterable[Airway],
        provenance: Provenance,
        airac: AiracCycle,
        free_route_regions: Iterable[FreeRouteRegion] = (),
    ) -> None:
        self._fixes = tuple(fixes)
        self._airways = tuple(airways)
        self._regions = tuple(free_route_regions)
        self._provenance = provenance
        self._airac = airac

    def load(self) -> LoadedNavdata:
        network = RouteNetwork(self._fixes, self._airways, self._regions)
        return LoadedNavdata(
            network=network, provenance=self._provenance, airac=self._airac
        )
