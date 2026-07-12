"""dcf-toolkit: a small, dependency-free DCF valuation library.

Educational tool. Nothing in this package is investment advice.
"""

from dcf_toolkit.wacc import CapitalStructure, cost_of_equity_capm, wacc
from dcf_toolkit.dcf import (
    DCFInputs,
    DCFResult,
    discount_factors,
    enterprise_value,
    present_value,
    project_fcf,
    run_dcf,
    terminal_value_exit_multiple,
    terminal_value_gordon,
)
from dcf_toolkit.sensitivity import format_table, sensitivity_table
from dcf_toolkit.scenarios import Scenario, run_scenarios

__all__ = [
    "CapitalStructure",
    "cost_of_equity_capm",
    "wacc",
    "DCFInputs",
    "DCFResult",
    "discount_factors",
    "enterprise_value",
    "present_value",
    "project_fcf",
    "run_dcf",
    "terminal_value_exit_multiple",
    "terminal_value_gordon",
    "format_table",
    "sensitivity_table",
    "Scenario",
    "run_scenarios",
]

__version__ = "0.1.0"
