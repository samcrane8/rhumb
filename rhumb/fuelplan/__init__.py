"""Fuel planning: rule-configurable fuel breakdown and weight feasibility.

Pure, dependency-free computation on top of `route-optimizer` output: a
`FuelPolicy` and `plan_fuel` produce a `FuelPlan` (taxi/trip/contingency/
alternate/final-reserve/extra with block and takeoff totals), plus takeoff-weight
and payload feasibility checks. See ``openspec/specs/fuel-planning``.
"""

from __future__ import annotations

from .plan import FuelPlan, plan_fuel
from .policy import FuelPolicy
from .weight import is_takeoff_feasible, max_payload_kg, takeoff_weight_kg

__all__ = [
    "FuelPolicy",
    "FuelPlan",
    "plan_fuel",
    "takeoff_weight_kg",
    "is_takeoff_feasible",
    "max_payload_kg",
]
