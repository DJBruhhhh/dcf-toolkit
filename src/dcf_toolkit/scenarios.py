"""Probability-weighted scenario analysis."""

from __future__ import annotations

import math
from dataclasses import dataclass

from dcf_toolkit.dcf import DCFInputs, DCFResult, run_dcf


@dataclass(frozen=True)
class Scenario:
    name: str
    inputs: DCFInputs
    probability: float


def run_scenarios(scenarios: list[Scenario]) -> tuple[dict[str, DCFResult], float]:
    """Run each scenario and return (results by name, probability-weighted equity value).

    Probabilities must sum to 1 (within a small tolerance).
    """
    if not scenarios:
        raise ValueError("At least one scenario is required")
    total_p = sum(s.probability for s in scenarios)
    if not math.isclose(total_p, 1.0, abs_tol=1e-9):
        raise ValueError(f"Scenario probabilities must sum to 1, got {total_p}")
    results = {s.name: run_dcf(s.inputs) for s in scenarios}
    weighted = sum(results[s.name].equity_value * s.probability for s in scenarios)
    return results, weighted
