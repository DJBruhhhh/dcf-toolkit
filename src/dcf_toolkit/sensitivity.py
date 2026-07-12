"""Sensitivity tables over discount rate and terminal growth."""

from __future__ import annotations

from dataclasses import replace

from dcf_toolkit.dcf import DCFInputs, run_dcf


def sensitivity_table(
    inputs: DCFInputs,
    discount_rates: list[float],
    terminal_growths: list[float],
    per_share: bool = False,
) -> list[list[float]]:
    """Grid of valuations: rows are discount rates, columns are terminal growth rates.

    Cells hold equity value, or value per share when per_share=True (requires
    shares_outstanding on the inputs). Combinations where the discount rate
    does not exceed terminal growth are returned as NaN.
    """
    if per_share and not inputs.shares_outstanding:
        raise ValueError("per_share=True requires shares_outstanding")
    rows = []
    for r in discount_rates:
        row = []
        for g in terminal_growths:
            if r <= g:
                row.append(float("nan"))
                continue
            result = run_dcf(replace(inputs, discount_rate=r, terminal_growth=g))
            row.append(result.value_per_share if per_share else result.equity_value)
        rows.append(row)
    return rows


def format_table(
    table: list[list[float]],
    discount_rates: list[float],
    terminal_growths: list[float],
    cell_format: str = "{:,.0f}",
) -> str:
    """Render a sensitivity grid as a plain-text table (WACC down, growth across)."""
    header = ["WACC \\ g"] + [f"{g:.2%}" for g in terminal_growths]
    body = []
    for r, row in zip(discount_rates, table):
        cells = ["n/a" if cell != cell else cell_format.format(cell) for cell in row]
        body.append([f"{r:.2%}"] + cells)
    widths = [max(len(line[i]) for line in [header] + body) for i in range(len(header))]
    def fmt(line: list[str]) -> str:
        return "  ".join(cell.rjust(w) for cell, w in zip(line, widths))
    rule = "-" * (sum(widths) + 2 * (len(widths) - 1))
    return "\n".join([fmt(header), rule] + [fmt(line) for line in body])
