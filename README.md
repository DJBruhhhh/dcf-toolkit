# dcf-toolkit

A small, dependency-free Python library for discounted cash flow valuation: CAPM cost of equity, WACC, two-stage DCF with Gordon growth or exit-multiple terminal values, mid-year convention, sensitivity tables, and probability-weighted scenarios.

Built by a CFA charterholder who wanted DCF math that is explicit, tested, and readable instead of buried in spreadsheet cells.

## Install

```bash
pip install .
```

No runtime dependencies. Python 3.10+.

## Quickstart

```python
from dcf_toolkit import (
    CapitalStructure, DCFInputs, cost_of_equity_capm, run_dcf, wacc,
)

re = cost_of_equity_capm(risk_free_rate=0.043, beta=1.1, equity_risk_premium=0.05)
r = wacc(CapitalStructure(
    market_value_equity=8_000, market_value_debt=2_000,
    cost_of_equity=re, cost_of_debt=0.055, tax_rate=0.24,
))

result = run_dcf(DCFInputs(
    base_fcf=520.0,
    growth_rates=[0.09, 0.08, 0.06, 0.05, 0.04],
    discount_rate=r,
    terminal_growth=0.025,
    net_debt=1_600.0,
    shares_outstanding=410.0,
    mid_year=True,
))

print(f"{result.value_per_share:.2f}")          # 21.38
print(f"{result.terminal_share_of_ev:.0%}")     # 75%
```

See [examples/widgetco.py](examples/widgetco.py) for the full worked example, including a value-per-share sensitivity table:

```
WACC \ g  1.50%  2.00%  2.50%  3.00%
------------------------------------
   7.68%  22.23  24.06  26.25  28.90
   8.18%  20.27  21.80  23.60  25.75
   8.68%  18.58  19.88  21.38  23.15
   9.18%  17.12  18.22  19.49  20.97
   9.68%  15.84  16.79  17.87  19.12
```

## What's in the box

| Module | Contents |
|---|---|
| `wacc` | CAPM cost of equity, market-value-weighted WACC |
| `dcf` | FCF projection, discounting (end-of-year or mid-year), Gordon growth and exit-multiple terminal values, `run_dcf` |
| `sensitivity` | Valuation grids over WACC and terminal growth, plain-text table formatting |
| `scenarios` | Probability-weighted bear/base/bull analysis |

Design choices worth knowing:

- **Mid-year convention** discounts year *t* at *t − 0.5* for interim flows; the terminal value stays at the end-of-year factor for the final forecast year.
- **Gordon growth guards**: the library raises rather than silently returning a negative terminal value when the discount rate does not exceed terminal growth. Sensitivity tables mark those cells `n/a`.
- **Terminal value share of EV** is reported on every run, because a DCF that is 90% terminal value is an assumption wearing a valuation costume.

## Tests

```bash
PYTHONPATH=src python3 -m unittest discover -s tests
```

## Disclaimer

Educational software. Nothing here is investment advice, and no output of this library should be the reason you buy or sell anything.

## License

MIT
