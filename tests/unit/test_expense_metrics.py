from decimal import Decimal
from unittest import TestCase

from src.analytics.expense_metrics import expense_summary, expenses_by_category, expenses_by_department


class ExpenseMetricsTests(TestCase):
    def test_summary_preserves_fractional_minor_units(self):
        records = iter([{"amount_minor": 100}, {"amount_minor": 101}])
        self.assertEqual(expense_summary(records), {
            "actual_spend_minor": 201,
            "transaction_count": 2,
            "average_amount_minor": Decimal("100.5"),
            "median_amount_minor": Decimal("100.5"),
        })

    def test_grouped_metrics(self):
        records = [
            {"department_id": "OPS", "category_id": "TRAVEL", "amount_minor": 300},
            {"department_id": "FIN", "category_id": "TRAVEL", "amount_minor": 100},
            {"department_id": "OPS", "category_id": "SOFTWARE", "amount_minor": 200},
        ]
        departments = expenses_by_department(records)
        self.assertEqual([(r["department_id"], r["actual_spend_minor"]) for r in departments],
                         [("FIN", 100), ("OPS", 500)])
        categories = expenses_by_category(records)
        self.assertEqual([(r["category_id"], r["transaction_count"]) for r in categories],
                         [("SOFTWARE", 1), ("TRAVEL", 2)])
        self.assertEqual(categories[1]["median_amount_minor"], Decimal(200))

    def test_empty_metrics(self):
        self.assertEqual(expense_summary([]), {
            "actual_spend_minor": 0,
            "transaction_count": 0,
            "average_amount_minor": None,
            "median_amount_minor": None,
        })
        self.assertEqual(expenses_by_department([]), [])
        self.assertEqual(expenses_by_category([]), [])
