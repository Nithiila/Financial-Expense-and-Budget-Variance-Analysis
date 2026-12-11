"""Collect one calendar month's report data from the initialized database."""

from datetime import date
from decimal import Decimal

from src.analytics.budget_variance import budget_comparisons, rollup_budget_comparisons
from src.analytics.expense_metrics import expense_summary
from src.analytics.monthly_trends import monthly_spending
from src.analytics.outlier_review import flag_transactions


def report_data(connection, month):
    period = date.fromisoformat(month)
    if period.day != 1 or period.isoformat() != month:
        raise ValueError("Month must be the first day in YYYY-MM-01 format.")

    transactions = [
        dict(row) for row in connection.execute(
            "SELECT * FROM transactions ORDER BY transaction_date, transaction_id"
        )
    ]
    budget_rows = budget_comparisons(connection)
    selected = [row for row in transactions if row["transaction_date"][:7] == month[:7]]
    detail = [row for row in budget_rows if row["month"] == month]
    first_month = min(
        [row["transaction_date"][:7] + "-01" for row in transactions]
        + [row["month"] for row in budget_rows]
        + [month]
    )
    trend = monthly_spending(transactions, start_month=first_month, end_month=month)
    summary = expense_summary(selected)
    budgeted = sum(row["budgeted_actual_minor"] for row in detail)
    budget_values = [row["budget_amount_minor"] for row in detail if row["budget_amount_minor"] is not None]
    budget = sum(budget_values) if budget_values else None
    variance = budgeted - budget if budget is not None else None
    summary.update({
        "budgeted_actual_minor": budgeted,
        "unbudgeted_actual_minor": summary["actual_spend_minor"] - budgeted,
        "budget_amount_minor": budget,
        "variance_minor": variance,
        "variance_pct": Decimal(variance) / budget if budget else None,
        "utilization_pct": Decimal(budgeted) / budget if budget else None,
        "mom_change_minor": trend[-1]["mom_change_minor"],
        "mom_change_pct": trend[-1]["mom_change_pct"] / 100 if trend[-1]["mom_change_pct"] is not None else None,
    })
    return {
        "month": month,
        "summary": summary,
        "departments": rollup_budget_comparisons(detail, "department_id"),
        "categories": rollup_budget_comparisons(detail, "category_id"),
        "trends": trend,
        "flagged": flag_transactions(selected),
    }
