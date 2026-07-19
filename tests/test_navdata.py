"""Requirements for the route-network capability."""

from datetime import date

import pytest

from rhumb.geo import Coordinate, great_circle_distance
from rhumb.navdata import (
    AiracCycle,
    Airway,
    Fix,
    FixKind,
    FreeRouteRegion,
    InMemoryNavdataSource,
    NavdataSource,
    Provenance,
    RouteNetwork,
)

# A simple A-B-C corridor plus an off-airway fix D.
A = Fix("A", Coordinate(40, -70), FixKind.WAYPOINT)
B = Fix("B", Coordinate(40, -60), FixKind.NAVAID)
C = Fix("C", Coordinate(40, -50), FixKind.WAYPOINT)
D = Fix("D", Coordinate(45, -55), FixKind.AIRPORT)
J80 = Airway("J80", ["A", "B", "C"])

PROV = Provenance("ourairports", "CC0-1.0", attribution="OurAirports", coverage="global airports")
AIRAC = AiracCycle("2407", date(2026, 7, 10), date(2026, 8, 6))


def _network(regions=()):
    return RouteNetwork([A, B, C, D], [J80], regions)


# --- Fix ---------------------------------------------------------------------

def test_fix_exposes_identifier_position_kind():
    assert A.identifier == "A"
    assert A.position.longitude == -70
    assert A.kind is FixKind.WAYPOINT


# --- Airway ------------------------------------------------------------------

def test_airway_retains_ordered_fixes():
    assert J80.name == "J80"
    assert J80.fixes == ("A", "B", "C")


def test_airway_single_fix_rejected():
    with pytest.raises(ValueError):
        Airway("X", ["A"])


# --- Route network graph -----------------------------------------------------

def test_neighbours_along_airway_with_airway_and_distance():
    net = _network()
    nbrs = {s.neighbour: s for s in net.neighbours("B")}
    assert set(nbrs) == {"A", "C"}
    assert nbrs["A"].airway == "J80"
    assert nbrs["A"].distance.nm == pytest.approx(
        great_circle_distance(A.position, B.position).nm
    )


def test_airway_segments_are_bidirectional():
    net = _network()
    assert "B" in {s.neighbour for s in net.neighbours("A")}


def test_fix_resolution_by_identifier():
    assert _network().fix("C") is C


def test_airway_referencing_unknown_fix_rejected():
    with pytest.raises(ValueError, match="Z"):
        RouteNetwork([A, B], [Airway("bad", ["A", "Z"])])


def test_neighbours_of_unknown_fix_raises():
    with pytest.raises(ValueError):
        _network().neighbours("nope")


def test_contains():
    net = _network()
    assert "A" in net and "Z" not in net


# --- Free-route airspace -----------------------------------------------------

def test_free_route_direct_connection_without_airway():
    # D is on no airway; a free-route region linking B and D makes them direct.
    net = _network([FreeRouteRegion("FRA", {"B", "D"})])
    nbrs = {s.neighbour: s for s in net.neighbours("D")}
    assert "B" in nbrs
    assert nbrs["B"].airway is None
    assert nbrs["B"].distance.nm == pytest.approx(
        great_circle_distance(B.position, D.position).nm
    )


# --- Navdata source ----------------------------------------------------------

def _source():
    return InMemoryNavdataSource([A, B, C, D], [J80], PROV, AIRAC)


def test_in_memory_source_produces_network():
    loaded = _source().load()
    assert isinstance(loaded.network, RouteNetwork)
    assert "A" in loaded.network and loaded.network.fix("B") is B


def test_source_is_substitutable():
    def consumer(src: NavdataSource):
        return src.load().network

    assert "C" in consumer(_source())


# --- Provenance & AIRAC ------------------------------------------------------

def test_provenance_carries_source_and_licence():
    loaded = _source().load()
    assert loaded.provenance.source_id == "ourairports"
    assert loaded.provenance.licence == "CC0-1.0"


def test_airac_valid_within_cycle():
    assert AIRAC.is_valid_at(date(2026, 7, 20)) is True
    assert AIRAC.is_valid_at(date(2026, 7, 10)) is True  # inclusive


def test_airac_invalid_outside_cycle():
    assert AIRAC.is_valid_at(date(2026, 8, 7)) is False


def test_airac_rejects_inverted_window():
    with pytest.raises(ValueError):
        AiracCycle("bad", date(2026, 8, 6), date(2026, 7, 10))
