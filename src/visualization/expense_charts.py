"""Grouped expense comparison charts."""

from pathlib import Path

from matplotlib import pyplot as plt

from .chart_style import ACTUAL, finish_figure, money_axis


def spending_chart(rows, dimension, title, path):
    """Plot actual spend by department or category from grouped KPI rows."""
    if dimension not in ("department_id", "category_id"):
        raise ValueError("Expected department_id or category_id.")
    rows = sorted(rows, key=lambda row: row["actual_spend_minor"])
    figure, axis = plt.subplots(figsize=(9, 5), layout="constrained")
    axis.barh(
        [row[dimension] for row in rows],
        [row["actual_spend_minor"] / 100 for row in rows],
        color=ACTUAL, label="Actual spend",
    )
    axis.set_title(title, loc="left", fontweight="bold")
    money_axis(axis)
    axis.legend(frameon=False)
    return finish_figure(figure, Path(path))


def department_spending_chart(rows, path):
    return spending_chart(rows, "department_id", "Spending by department", path)


def category_spending_chart(rows, path):
    return spending_chart(rows, "category_id", "Expense distribution by category", path)
