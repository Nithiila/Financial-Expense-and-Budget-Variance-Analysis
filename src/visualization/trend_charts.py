"""Monthly expense trend chart."""

from pathlib import Path

from matplotlib import pyplot as plt

from .chart_style import ACTUAL, finish_figure, money_axis


def monthly_expense_chart(rows, path):
    """Plot chronological rows from monthly_spending, saving a PNG."""
    rows = sorted(rows, key=lambda row: row["month"])
    figure, axis = plt.subplots(figsize=(10, 5), layout="constrained")
    axis.plot(
        [row["month"][:7] for row in rows],
        [row["actual_spend_minor"] / 100 for row in rows],
        color=ACTUAL, marker="o", linewidth=2.2, label="Actual spend",
    )
    axis.set_title("Monthly expense trend", loc="left", fontweight="bold")
    axis.tick_params(axis="x", rotation=45)
    axis.set_ylim(bottom=0)
    money_axis(axis, "y")
    axis.legend(frameon=False)
    return finish_figure(figure, Path(path))
