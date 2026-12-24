"""Vendor spending summaries for the selected transaction records."""

from src.analytics.expense_metrics import _expenses_by


def expenses_by_vendor(records):
    """Return one summary per vendor, sorted by vendor ID."""
    return _expenses_by(records, "vendor_id")
