"""Calendar-month totals and changes for validated expense rows."""

from collections import defaultdict
from datetime import date
from decimal import Decimal


def _month_index(value):
    day = date.fromisoformat(value)
    return (day.year - 1) * 12 + day.month - 1


def monthly_spending(records, *, start_month=None, end_month=None):
    """Return chronological totals for inclusive coverage, including zero months.

    Bounds, when supplied together, are first-of-month ISO date strings.
    Otherwise coverage spans the first and last transaction months.
    """
    if (start_month is None) != (end_month is None):
        raise ValueError("Supply both coverage bounds or neither.")
    if start_month is not None:
        if any(date.fromisoformat(value).day != 1 for value in (start_month, end_month)):
            raise ValueError("Coverage bounds must be the first day of a month.")
        first, last = _month_index(start_month), _month_index(end_month)
        if first > last:
            raise ValueError("Start month must be on or before end month.")

    totals = defaultdict(int)
    for row in records:
        month = _month_index(row["transaction_date"])
        if start_month is None or first <= month <= last:
            totals[month] += row["amount_minor"]
    if start_month is None:
        if not totals:
            return []
        first, last = min(totals), max(totals)

    results = []
    prior = None
    cumulative = 0
    for month in range(first, last + 1):
        year, month_of_year = divmod(month, 12)
        actual = totals.get(month, 0)
        cumulative += actual
        change = None if prior is None else actual - prior
        results.append({
            "month": date(year + 1, month_of_year + 1, 1).isoformat(),
            "actual_spend_minor": actual,
            "mom_change_minor": change,
            "mom_change_pct": Decimal(change * 100) / prior if prior else None,
            "cumulative_spend_minor": cumulative,
        })
        prior = actual
    return results


def _grouped_trends(records, dimension, *, start_month=None, end_month=None):
    records = list(records)
    coverage = monthly_spending(records, start_month=start_month, end_month=end_month)
    if not coverage:
        return []

    groups = defaultdict(list)
    first = _month_index(coverage[0]["month"])
    last = _month_index(coverage[-1]["month"])
    for row in records:
        if first <= _month_index(row["transaction_date"]) <= last:
            groups[row[dimension]].append(row)

    results = []
    for key in sorted(groups):
        for month in monthly_spending(
            groups[key],
            start_month=coverage[0]["month"],
            end_month=coverage[-1]["month"],
        ):
            results.append({dimension: key, **month})
    return results


def department_trends(records, *, start_month=None, end_month=None):
    """Return one chronological series per department found in the records."""
    return _grouped_trends(
        records, "department_id", start_month=start_month, end_month=end_month
    )


def category_trends(records, *, start_month=None, end_month=None):
    """Return one chronological series per category found in the records."""
    return _grouped_trends(
        records, "category_id", start_month=start_month, end_month=end_month
    )
