from decimal import Decimal
from unittest import TestCase

from src.analytics.monthly_trends import monthly_spending


class MonthlySpendingTests(TestCase):
    def test_calendar_gap_and_year_boundary(self):
        rows = monthly_spending([
            {"transaction_date": "2027-03-01", "amount_minor": 300},
            {"transaction_date": "2027-02-10", "amount_minor": 200},
            {"transaction_date": "2026-12-31", "amount_minor": 100},
            {"transaction_date": "2027-02-15", "amount_minor": 50},
        ])
        self.assertEqual([tuple(row.values()) for row in rows], [
            ("2026-12-01", 100, None, None),
            ("2027-01-01", 0, -100, Decimal(-100)),
            ("2027-02-01", 250, 250, None),
            ("2027-03-01", 300, 50, Decimal(20)),
        ])

    def test_empty_with_and_without_coverage(self):
        self.assertEqual(monthly_spending([]), [])
        rows = monthly_spending([], start_month="2026-02-01", end_month="2026-03-01")
        self.assertEqual([row["actual_spend_minor"] for row in rows], [0, 0])
        self.assertEqual([row["mom_change_minor"] for row in rows], [None, 0])
        self.assertTrue(all(row["mom_change_pct"] is None for row in rows))

    def test_invalid_bounds(self):
        for bounds in (
            {"start_month": "2026-01-01"},
            {"start_month": "2026-01-02", "end_month": "2026-02-01"},
            {"start_month": "2026-02-01", "end_month": "2026-01-01"},
        ):
            with self.subTest(bounds=bounds), self.assertRaises(ValueError):
                monthly_spending([], **bounds)
