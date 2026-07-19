"""Provenance and AIRAC validity metadata for navdata.

First-class metadata, not decoration: `licence` is what lets an application
enforce the bundling firewall (CC0 default may ship; non-commercial or restricted
data may not), and `AiracCycle` makes data validity explicit rather than assumed.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class Provenance:
    """Where a navdata set came from and under what licence.

    - ``source_id``: identifier of the data source (e.g. "ourairports").
    - ``licence``: SPDX-like or descriptive licence string (e.g. "CC0-1.0").
    - ``attribution``: attribution text to reproduce, if required.
    - ``coverage``: human-readable coverage descriptor, so gaps are visible.
    """

    source_id: str
    licence: str
    attribution: str = ""
    coverage: str = ""


@dataclass(frozen=True)
class AiracCycle:
    """An AIRAC cycle with an explicit validity window.

    - ``cycle_id``: the AIRAC identifier (e.g. "2407").
    - ``effective`` / ``expiry``: the inclusive validity window.
    """

    cycle_id: str
    effective: date
    expiry: date

    def __post_init__(self) -> None:
        if self.expiry < self.effective:
            raise ValueError("AIRAC expiry must not precede effective date")

    def is_valid_at(self, on: date) -> bool:
        """Whether the cycle is valid on ``on`` (inclusive of both endpoints)."""
        return self.effective <= on <= self.expiry
