"""Calculate selected dashboard metrics from the shared filters."""

from decimal import Decimal

from src.analytics.budget_variance import rollup_budget_comparisons
from src.analytics.expense_metrics import expense_summary, expenses_by_department
from src.analytics.monthly_trends import monthly_spending
from src.analytics.vendor_analysis import expenses_by_vendor

from .filter_service import filter_comparisons, filter_transactions


def dashboard_metrics(transactions, comparisons, filters):
    selected_transactions = filter_transactions(transactions, filters)
    selected_comparisons = filter_comparisons(comparisons, filters)
    summary = expense_summary(selected_transactions)
    trend = monthly_spending(
        selected_transactions,
        start_month=filters.start_month,
        end_month=filters.end_month,
    )
    budget_values = [
        row["budget_amount_minor"] for row in selected_comparisons
        if row["budget_amount_minor"] is not None
    ]
    budgeted_actual = sum(row["budgeted_actual_minor"] for row in selected_comparisons)
    budget = sum(budget_values) if budget_values else None
    variance = budgeted_actual - budget if budget is not None else None
    over_budget = [
        row for row in selected_comparisons
        if row["variance_minor"] is not None and row["variance_minor"] > 0
    ]
    under_budget = [
        row for row in selected_comparisons
        if row["variance_minor"] is not None and row["variance_minor"] < 0
    ]
    return {
        "transactions": selected_transactions,
        "comparisons": selected_comparisons,
        "summary": summary,
        "trend": trend,
        "budget_amount_minor": budget,
        "budgeted_actual_minor": budgeted_actual,
        "unbudgeted_actual_minor": summary["actual_spend_minor"] - budgeted_actual,
        "variance_minor": variance,
        "utilization_pct": Decimal(budgeted_actual * 100) / budget if budget else None,
        "over_budget_groups": len(over_budget),
        "over_budget_minor": sum(row["variance_minor"] for row in over_budget),
        "under_budget_groups": len(under_budget),
        "under_budget_minor": -sum(row["variance_minor"] for row in under_budget),
        "department_spending": expenses_by_department(selected_transactions),
        "vendor_spending": expenses_by_vendor(selected_transactions),
        "departments": rollup_budget_comparisons(selected_comparisons, "department_id"),
        "categories": rollup_budget_comparisons(selected_comparisons, "category_id"),
    }


def ranked_comparisons(rows, dimension):
    """Add descending spending and variance ranks to budget rollups."""
    if dimension not in ("department_id", "category_id"):
        raise ValueError("Expected department_id or category_id.")
    spending_order = sorted(rows, key=lambda row: (-row["actual_spend_minor"], row[dimension]))
    variance_order = sorted(
        (row for row in rows if row["variance_minor"] is not None),
        key=lambda row: (-row["variance_minor"], row[dimension]),
    )
    spending_ranks = {
        row[dimension]: rank for rank, row in enumerate(spending_order, start=1)
    }
    variance_ranks = {
        row[dimension]: rank for rank, row in enumerate(variance_order, start=1)
    }
    return [
        {
            **row,
            "spending_rank": spending_ranks[row[dimension]],
            "variance_rank": variance_ranks.get(row[dimension]),
        }
        for row in spending_order
    ]
