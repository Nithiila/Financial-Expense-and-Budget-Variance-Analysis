"""Calculate selected dashboard metrics from the shared filters."""

from src.analytics.budget_variance import rollup_budget_comparisons
from src.analytics.expense_metrics import expense_summary
from src.analytics.monthly_trends import monthly_spending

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
    return {
        "transactions": selected_transactions,
        "comparisons": selected_comparisons,
        "summary": summary,
        "trend": trend,
        "budget_amount_minor": budget,
        "budgeted_actual_minor": budgeted_actual,
        "unbudgeted_actual_minor": summary["actual_spend_minor"] - budgeted_actual,
        "variance_minor": budgeted_actual - budget if budget is not None else None,
        "departments": rollup_budget_comparisons(selected_comparisons, "department_id"),
        "categories": rollup_budget_comparisons(selected_comparisons, "category_id"),
    }
