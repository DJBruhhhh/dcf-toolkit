"""Worked example: valuing a fictional industrial, WidgetCo.

Run from the repo root:
    PYTHONPATH=src python3 examples/widgetco.py
"""

from dcf_toolkit import (
    CapitalStructure,
    DCFInputs,
    cost_of_equity_capm,
    format_table,
    run_dcf,
    sensitivity_table,
    wacc,
)

# --- Cost of capital -------------------------------------------------------
re = cost_of_equity_capm(risk_free_rate=0.043, beta=1.1, equity_risk_premium=0.05)
structure = CapitalStructure(
    market_value_equity=8_000,   # $8.0bn
    market_value_debt=2_000,     # $2.0bn
    cost_of_equity=re,
    cost_of_debt=0.055,
    tax_rate=0.24,
)
r = wacc(structure)

# --- DCF -------------------------------------------------------------------
inputs = DCFInputs(
    base_fcf=520.0,                                  # $520m trailing FCFF
    growth_rates=[0.09, 0.08, 0.06, 0.05, 0.04],     # 5-year fade
    discount_rate=r,
    terminal_growth=0.025,
    net_debt=1_600.0,
    shares_outstanding=410.0,                        # millions
    mid_year=True,
)
result = run_dcf(inputs)

print(f"Cost of equity (CAPM): {re:.2%}")
print(f"WACC:                  {r:.2%}\n")
print(f"PV of explicit FCF:    ${result.pv_explicit:,.0f}m")
print(f"PV of terminal value:  ${result.pv_terminal:,.0f}m  "
      f"({result.terminal_share_of_ev:.0%} of EV)")
print(f"Enterprise value:      ${result.enterprise_value:,.0f}m")
print(f"Equity value:          ${result.equity_value:,.0f}m")
print(f"Value per share:       ${result.value_per_share:,.2f}\n")

# --- Sensitivity: value per share across WACC and terminal growth ----------
rates = [r - 0.01, r - 0.005, r, r + 0.005, r + 0.01]
growths = [0.015, 0.02, 0.025, 0.03]
table = sensitivity_table(inputs, rates, growths, per_share=True)
print("Value per share sensitivity:")
print(format_table(table, rates, growths, cell_format="{:,.2f}"))
