"""Expense KPIs for validated records with amounts in integer minor units."""

from collections import defaultdict
from decimal import Decimal
from statistics import median


def expense_summary(records):
    """Return totals and transaction-level averages for an iterable of rows."""
    amounts = [row["amount_minor"] for row in records]
    total = sum(amounts)
    count = len(amounts)
    return {
        "actual_spend_minor": total,
        "transaction_count": count,
        "average_amount_minor": Decimal(total) / count if count else None,
        "median_amount_minor": median(map(Decimal, amounts)) if count else None,
    }


def _expenses_by(records, dimension):
    groups = defaultdict(list)
    for row in records:
        groups[row[dimension]].append(row)
    return [
        {dimension: key, **expense_summary(groups[key])}
        for key in sorted(groups)
    ]


def expenses_by_department(records):
    return _expenses_by(records, "department_id")


def expenses_by_category(records):
    return _expenses_by(records, "category_id")
