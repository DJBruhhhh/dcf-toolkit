"""Two-stage DCF: explicit forecast period plus terminal value."""

from __future__ import annotations

from dataclasses import dataclass, field


def project_fcf(base_fcf: float, growth_rates: list[float]) -> list[float]:
    """Project free cash flows from a base-year figure.

    growth_rates has one entry per forecast year; the first entry grows the
    base year into year 1. Returns one FCF per forecast year.
    """
    if not growth_rates:
        raise ValueError("At least one forecast year is required")
    flows = []
    fcf = base_fcf
    for g in growth_rates:
        fcf *= 1 + g
        flows.append(fcf)
    return flows


def discount_factors(rate: float, periods: int, mid_year: bool = False) -> list[float]:
    """Discount factors for periods 1..n.

    mid_year=True applies the mid-year convention (cash arrives evenly through
    the year, so year t discounts at t - 0.5).
    """
    if rate <= -1:
        raise ValueError("Discount rate must be greater than -100%")
    offset = 0.5 if mid_year else 0.0
    return [(1 + rate) ** -(t - offset) for t in range(1, periods + 1)]


def present_value(cash_flows: list[float], rate: float, mid_year: bool = False) -> float:
    """Present value of a series of end-of-period cash flows starting in year 1."""
    factors = discount_factors(rate, len(cash_flows), mid_year=mid_year)
    return sum(cf * f for cf, f in zip(cash_flows, factors))


def terminal_value_gordon(final_fcf: float, discount_rate: float, terminal_growth: float) -> float:
    """Gordon growth terminal value as of the final forecast year.

    TV = FCF_n * (1 + g) / (r - g). Requires r > g.
    """
    if discount_rate <= terminal_growth:
        raise ValueError(
            f"Discount rate ({discount_rate:.2%}) must exceed terminal growth "
            f"({terminal_growth:.2%}) for the Gordon growth model to converge"
        )
    return final_fcf * (1 + terminal_growth) / (discount_rate - terminal_growth)


def terminal_value_exit_multiple(terminal_metric: float, multiple: float) -> float:
    """Exit-multiple terminal value, e.g. terminal EBITDA times an EV/EBITDA multiple."""
    if multiple < 0:
        raise ValueError("Exit multiple must be non-negative")
    return terminal_metric * multiple


def enterprise_value(
    cash_flows: list[float],
    terminal_value: float,
    rate: float,
    mid_year: bool = False,
) -> tuple[float, float, float]:
    """Enterprise value from explicit cash flows and a terminal value.

    The terminal value is discounted from the final forecast year at the
    end-of-year factor (standard treatment, including under the mid-year
    convention for interim flows).

    Returns (enterprise_value, pv_explicit, pv_terminal).
    """
    pv_explicit = present_value(cash_flows, rate, mid_year=mid_year)
    tv_factor = (1 + rate) ** -len(cash_flows)
    pv_terminal = terminal_value * tv_factor
    return pv_explicit + pv_terminal, pv_explicit, pv_terminal


@dataclass(frozen=True)
class DCFInputs:
    """Everything needed for a two-stage FCFF valuation.

    Attributes:
        base_fcf: last actual-year free cash flow to the firm.
        growth_rates: one growth rate per explicit forecast year.
        discount_rate: WACC, decimal.
        terminal_growth: perpetuity growth rate, decimal.
        net_debt: total debt minus cash, subtracted to reach equity value.
        shares_outstanding: diluted shares, for per-share value (optional).
        mid_year: apply the mid-year discounting convention.
    """

    base_fcf: float
    growth_rates: list[float] = field(default_factory=list)
    discount_rate: float = 0.10
    terminal_growth: float = 0.02
    net_debt: float = 0.0
    shares_outstanding: float | None = None
    mid_year: bool = False


@dataclass(frozen=True)
class DCFResult:
    projected_fcf: list[float]
    pv_explicit: float
    pv_terminal: float
    enterprise_value: float
    equity_value: float
    value_per_share: float | None
    terminal_share_of_ev: float


def run_dcf(inputs: DCFInputs) -> DCFResult:
    """Run a two-stage Gordon growth DCF from a DCFInputs bundle."""
    flows = project_fcf(inputs.base_fcf, inputs.growth_rates)
    tv = terminal_value_gordon(flows[-1], inputs.discount_rate, inputs.terminal_growth)
    ev, pv_explicit, pv_terminal = enterprise_value(
        flows, tv, inputs.discount_rate, mid_year=inputs.mid_year
    )
    equity = ev - inputs.net_debt
    per_share = (
        equity / inputs.shares_outstanding if inputs.shares_outstanding else None
    )
    return DCFResult(
        projected_fcf=flows,
        pv_explicit=pv_explicit,
        pv_terminal=pv_terminal,
        enterprise_value=ev,
        equity_value=equity,
        value_per_share=per_share,
        terminal_share_of_ev=pv_terminal / ev if ev else float("nan"),
    )
