from unittest import TestCase

from app.services.analytics_service import dashboard_metrics, ranked_comparisons
from app.services.filter_service import DashboardFilters, available_filters


class DashboardFilterTests(TestCase):
    def test_filters_reconcile_budgeted_and_unbudgeted_actuals(self):
        transactions = [
            {"transaction_date": "2026-01-02", "department_id": "OPS", "category_id": "TRAVEL", "vendor_id": "V001", "amount_minor": 100},
            {"transaction_date": "2026-02-02", "department_id": "OPS", "category_id": "TRAVEL", "vendor_id": "V001", "amount_minor": 200},
            {"transaction_date": "2026-02-03", "department_id": "FIN", "category_id": "TRAVEL", "vendor_id": "V002", "amount_minor": 300},
        ]
        comparisons = [
            {"month": "2026-01-01", "department_id": "OPS", "category_id": "TRAVEL",
             "actual_spend_minor": 100, "budgeted_actual_minor": 100,
             "budget_amount_minor": 150, "variance_minor": -50},
            {"month": "2026-02-01", "department_id": "OPS", "category_id": "TRAVEL",
             "actual_spend_minor": 200, "budgeted_actual_minor": 200,
             "budget_amount_minor": 100, "variance_minor": 100},
            {"month": "2026-02-01", "department_id": "FIN", "category_id": "TRAVEL",
             "actual_spend_minor": 300, "budgeted_actual_minor": 0,
             "budget_amount_minor": None, "variance_minor": None},
        ]
        self.assertEqual(available_filters(transactions, comparisons)[0], ["2026-01-01", "2026-02-01"])
        selected = DashboardFilters("2026-02-01", "2026-02-01", ("OPS",), ("TRAVEL",))
        result = dashboard_metrics(transactions, comparisons, selected)
        self.assertEqual(result["summary"]["actual_spend_minor"], 200)
        self.assertEqual(result["variance_minor"], 100)
        self.assertEqual(result["budget_amount_minor"], 100)
        self.assertEqual(result["utilization_pct"], 200)
        self.assertEqual(result["over_budget_groups"], 1)
        self.assertEqual(result["over_budget_minor"], 100)
        self.assertEqual(result["under_budget_groups"], 0)
        self.assertEqual(result["under_budget_minor"], 0)
        self.assertEqual(result["department_spending"][0]["actual_spend_minor"], 200)
        self.assertEqual(result["unbudgeted_actual_minor"], 0)
        self.assertEqual([row["actual_spend_minor"] for row in result["trend"]], [200])

    def test_under_budget_and_missing_budget(self):
        transactions = [
            {"transaction_date": "2026-01-02", "department_id": "OPS", "category_id": "TRAVEL", "vendor_id": "V001", "amount_minor": 50},
            {"transaction_date": "2026-01-03", "department_id": "FIN", "category_id": "TRAVEL", "vendor_id": "V002", "amount_minor": 25},
        ]
        comparisons = [
            {"month": "2026-01-01", "department_id": "OPS", "category_id": "TRAVEL",
             "actual_spend_minor": 50, "budgeted_actual_minor": 50,
             "budget_amount_minor": 100, "variance_minor": -50},
            {"month": "2026-01-01", "department_id": "FIN", "category_id": "TRAVEL",
             "actual_spend_minor": 25, "budgeted_actual_minor": 0,
             "budget_amount_minor": None, "variance_minor": None},
        ]
        selected = DashboardFilters("2026-01-01", "2026-01-01", ("OPS", "FIN"), ("TRAVEL",))
        result = dashboard_metrics(transactions, comparisons, selected)
        self.assertEqual(result["summary"]["actual_spend_minor"], 75)
        self.assertEqual(result["under_budget_groups"], 1)
        self.assertEqual(result["under_budget_minor"], 50)
        self.assertEqual(result["unbudgeted_actual_minor"], 25)
        self.assertEqual(result["utilization_pct"], 50)

    def test_ranked_comparisons_keep_unbudgeted_rows(self):
        rows = [
            {"department_id": "OPS", "actual_spend_minor": 300, "variance_minor": -20},
            {"department_id": "FIN", "actual_spend_minor": 500, "variance_minor": 100},
            {"department_id": "MKT", "actual_spend_minor": 400, "variance_minor": None},
        ]
        ranked = ranked_comparisons(rows, "department_id")
        self.assertEqual(
            [(row["department_id"], row["spending_rank"], row["variance_rank"]) for row in ranked],
            [("FIN", 1, 1), ("MKT", 2, None), ("OPS", 3, 2)],
        )
