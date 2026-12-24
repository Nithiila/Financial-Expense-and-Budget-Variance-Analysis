from unittest import TestCase

from app.services.analytics_service import dashboard_metrics
from app.services.filter_service import DashboardFilters
from src.analytics.vendor_analysis import expenses_by_vendor


class VendorAnalysisTests(TestCase):
    def test_totals_and_shared_filters(self):
        rows = [
            {"transaction_date": "2026-01-02", "department_id": "OPS", "category_id": "TRAVEL", "vendor_id": "V002", "amount_minor": 125},
            {"transaction_date": "2026-02-02", "department_id": "OPS", "category_id": "TRAVEL", "vendor_id": "V001", "amount_minor": 250},
            {"transaction_date": "2026-02-03", "department_id": "OPS", "category_id": "TRAVEL", "vendor_id": "V001", "amount_minor": 50},
            {"transaction_date": "2026-02-04", "department_id": "FIN", "category_id": "TRAVEL", "vendor_id": "V002", "amount_minor": 500},
        ]
        self.assertEqual(
            [(row["vendor_id"], row["transaction_count"], row["actual_spend_minor"]) for row in expenses_by_vendor(rows)],
            [("V001", 2, 300), ("V002", 2, 625)],
        )
        selected = dashboard_metrics(
            rows, [], DashboardFilters("2026-02-01", "2026-02-01", ("OPS",), ("TRAVEL",))
        )
        self.assertEqual([(row["vendor_id"], row["actual_spend_minor"]) for row in selected["vendor_spending"]], [("V001", 300)])
        self.assertEqual(expenses_by_vendor([]), [])
