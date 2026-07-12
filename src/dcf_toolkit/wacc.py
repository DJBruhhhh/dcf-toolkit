"""Cost of capital: CAPM cost of equity and WACC."""

from __future__ import annotations

from dataclasses import dataclass


def cost_of_equity_capm(risk_free_rate: float, beta: float, equity_risk_premium: float) -> float:
    """CAPM: Re = Rf + beta * ERP.

    All rates are decimals (0.045 = 4.5%).
    """
    return risk_free_rate + beta * equity_risk_premium


@dataclass(frozen=True)
class CapitalStructure:
    """Market-value capital structure and component costs.

    Attributes:
        market_value_equity: market value of equity (same currency unit as debt).
        market_value_debt: market value of interest-bearing debt.
        cost_of_equity: required return on equity, decimal.
        cost_of_debt: pre-tax cost of debt, decimal.
        tax_rate: marginal tax rate, decimal.
    """

    market_value_equity: float
    market_value_debt: float
    cost_of_equity: float
    cost_of_debt: float
    tax_rate: float

    def __post_init__(self) -> None:
        if self.market_value_equity < 0 or self.market_value_debt < 0:
            raise ValueError("Market values must be non-negative")
        if self.market_value_equity + self.market_value_debt == 0:
            raise ValueError("Total capitalization must be positive")
        if not 0 <= self.tax_rate < 1:
            raise ValueError("Tax rate must be in [0, 1)")


def wacc(structure: CapitalStructure) -> float:
    """Weighted average cost of capital.

    WACC = E/V * Re + D/V * Rd * (1 - t), using market-value weights.
    """
    total = structure.market_value_equity + structure.market_value_debt
    weight_equity = structure.market_value_equity / total
    weight_debt = structure.market_value_debt / total
    return (
        weight_equity * structure.cost_of_equity
        + weight_debt * structure.cost_of_debt * (1 - structure.tax_rate)
    )
