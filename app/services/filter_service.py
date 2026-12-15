"""Shared dashboard filters for transaction and budget records."""

from dataclasses import dataclass


@dataclass(frozen=True)
class DashboardFilters:
    start_month: str
    end_month: str
    departments: tuple[str, ...]
    categories: tuple[str, ...]


def available_filters(transactions, comparisons):
    months = sorted(
        {row["transaction_date"][:7] + "-01" for row in transactions}
        | {row["month"] for row in comparisons}
    )
    departments = sorted(
        {row["department_id"] for row in transactions}
        | {row["department_id"] for row in comparisons}
    )
    categories = sorted(
        {row["category_id"] for row in transactions}
        | {row["category_id"] for row in comparisons}
    )
    return months, departments, categories


def filter_transactions(transactions, filters):
    return [
        row for row in transactions
        if filters.start_month <= row["transaction_date"][:7] + "-01" <= filters.end_month
        and row["department_id"] in filters.departments
        and row["category_id"] in filters.categories
    ]


def filter_comparisons(comparisons, filters):
    return [
        row for row in comparisons
        if filters.start_month <= row["month"] <= filters.end_month
        and row["department_id"] in filters.departments
        and row["category_id"] in filters.categories
    ]
