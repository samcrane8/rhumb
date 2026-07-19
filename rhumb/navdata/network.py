"""RouteNetwork: the searchable navdata graph."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Optional

from ..geo import Distance, great_circle_distance
from .model import Airway, Fix, FreeRouteRegion


@dataclass(frozen=True)
class Segment:
    """A connection from one fix to a neighbouring fix.

    ``airway`` is the airway name for an airway segment, or ``None`` for a
    free-route direct connection.
    """

    neighbour: str
    airway: Optional[str]
    distance: Distance


class RouteNetwork:
    """A graph of fixes connected by airway and free-route segments.

    Adjacency is built eagerly at construction so neighbour lookups are fast and
    so coverage gaps (an airway referencing an unknown fix) surface at load rather
    than mid-search.
    """

    def __init__(
        self,
        fixes: Iterable[Fix],
        airways: Iterable[Airway] = (),
        free_route_regions: Iterable[FreeRouteRegion] = (),
    ) -> None:
        self._fixes: dict[str, Fix] = {f.identifier: f for f in fixes}
        self._adjacency: dict[str, list[Segment]] = {
            fid: [] for fid in self._fixes
        }

        for airway in airways:
            for a, b in zip(airway.fixes, airway.fixes[1:]):
                self._add_edge(a, b, airway.name)

        for region in free_route_regions:
            members = [m for m in region.members]
            for i, a in enumerate(members):
                for b in members[i + 1 :]:
                    self._add_edge(a, b, None)

    def _require_fix(self, fix_id: str, context: str) -> Fix:
        try:
            return self._fixes[fix_id]
        except KeyError:
            raise ValueError(
                f"{context} references unknown fix {fix_id!r}"
            ) from None

    def _add_edge(self, a: str, b: str, airway: Optional[str]) -> None:
        fa = self._require_fix(a, "airway" if airway else "free-route region")
        fb = self._require_fix(b, "airway" if airway else "free-route region")
        dist = great_circle_distance(fa.position, fb.position)
        self._adjacency[a].append(Segment(b, airway, dist))
        self._adjacency[b].append(Segment(a, airway, dist))

    def fix(self, fix_id: str) -> Fix:
        """Resolve a fix by identifier."""
        return self._require_fix(fix_id, "lookup")

    def __contains__(self, fix_id: object) -> bool:
        return fix_id in self._fixes

    def neighbours(self, fix_id: str) -> tuple[Segment, ...]:
        """The segments leaving ``fix_id`` (airway and free-route)."""
        self._require_fix(fix_id, "neighbours")
        return tuple(self._adjacency[fix_id])
