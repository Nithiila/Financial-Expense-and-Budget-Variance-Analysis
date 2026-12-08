"""Budget comparisons and rollups in integer minor units."""

from collections import defaultdict
from decimal import Decimal
from pathlib import Path

from src.data_validation.schema_definitions import BUDGET_KEY


QUERY = Path(__file__).resolve().parents[2] / "sql" / "analysis" / "budget_variance.sql"


def _metrics(actual, budgeted_actual, budget):
    variance = None if budget is None else budgeted_actual - budget
    if variance is None:
        status = "unbudgeted"
    elif variance > 0:
        status = "over budget"
    elif variance < 0:
        status = "under budget"
    else:
        status = "on budget"

    return {
        "actual_spend_minor": actual,
        "budgeted_actual_minor": budgeted_actual,
        "unbudgeted_actual_minor": actual - budgeted_actual,
        "budget_amount_minor": budget,
        "variance_minor": variance,
        "variance_pct": Decimal(variance * 100) / budget if budget else None,
        "utilization_pct": Decimal(budgeted_actual * 100) / budget if budget else None,
        "status": status,
    }


def budget_comparisons(connection):
    """Query and classify one row per month, department, and category."""
    rows = connection.execute(QUERY.read_text(encoding="utf-8"))
    return [
        {
            "month": month, "department_id": department, "category_id": category,
            **_metrics(actual, actual if budget is not None else 0, budget),
        }
        for month, department, category, actual, budget, _ in rows
    ]


def rollup_budget_comparisons(comparisons, dimension):
    """Summarize detail comparisons by month, department, or category."""
    if dimension not in BUDGET_KEY:
        raise ValueError(f"Unsupported budget dimension: {dimension}")

    groups = defaultdict(list)
    for row in comparisons:
        groups[row[dimension]].append(row)

    summary = []
    for key, rows in sorted(groups.items()):
        budgets = [row["budget_amount_minor"] for row in rows if row["budget_amount_minor"] is not None]
        actual = sum(row["actual_spend_minor"] for row in rows)
        budgeted_actual = sum(row["budgeted_actual_minor"] for row in rows)
        summary.append({
            dimension: key,
            **_metrics(actual, budgeted_actual, sum(budgets) if budgets else None),
        })
    return summary
