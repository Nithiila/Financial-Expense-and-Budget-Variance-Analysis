"""Budget comparison and overspend ranking charts."""

from pathlib import Path

from matplotlib import pyplot as plt
from matplotlib.patches import Patch

from .chart_style import ACTUAL, BUDGET, OVER, UNDER, finish_figure, money_axis


def budget_actual_chart(rows, dimension, path):
    """Compare allocated budget and matched actuals at one reporting grain."""
    if dimension not in ("month", "department_id", "category_id"):
        raise ValueError("Unsupported comparison dimension.")
    rows = [row for row in rows if row["budget_amount_minor"] is not None]
    rows.sort(key=lambda row: row[dimension])
    labels = [row[dimension][:7] if dimension == "month" else row[dimension] for row in rows]
    positions = range(len(rows))
    figure, axis = plt.subplots(figsize=(10, 5), layout="constrained")
    axis.bar(
        [position - 0.2 for position in positions],
        [row["budgeted_actual_minor"] / 100 for row in rows],
        width=0.4, color=ACTUAL, label="Budgeted actual",
    )
    axis.bar(
        [position + 0.2 for position in positions],
        [row["budget_amount_minor"] / 100 for row in rows],
        width=0.4, color=BUDGET, label="Budget",
    )
    axis.set_xticks(list(positions), labels, rotation=45, ha="right")
    axis.set_title("Budget versus actual", loc="left", fontweight="bold")
    money_axis(axis, "y")
    axis.legend(frameon=False)
    return finish_figure(figure, Path(path))


def variance_ranking_chart(rows, dimension, path, limit=10):
    """Rank budgeted groups by largest positive amount variance."""
    if dimension not in ("month", "department_id", "category_id"):
        raise ValueError("Unsupported ranking dimension.")
    if limit < 1:
        raise ValueError("Limit must be positive.")
    rows = [row for row in rows if row["variance_minor"] is not None]
    rows = sorted(rows, key=lambda row: row["variance_minor"], reverse=True)[:limit]
    rows.reverse()
    figure, axis = plt.subplots(figsize=(9, 5), layout="constrained")
    axis.barh(
        [row[dimension][:7] if dimension == "month" else row[dimension] for row in rows],
        [row["variance_minor"] / 100 for row in rows],
        color=[OVER if row["variance_minor"] > 0 else UNDER for row in rows],
    )
    axis.set_title("Variance ranking (actual minus budget)", loc="left", fontweight="bold")
    money_axis(axis)
    axis.axvline(0, color="#374151", linewidth=0.8)
    axis.legend(
        handles=[Patch(color=OVER, label="Over budget"), Patch(color=UNDER, label="Under budget")],
        frameon=False,
    )
    return finish_figure(figure, Path(path))
