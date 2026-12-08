import sqlite3
from contextlib import closing
from decimal import Decimal
from unittest import TestCase

from src.analytics.budget_variance import budget_comparisons, rollup_budget_comparisons
from src.database.connection import SCHEMA_PATH
from src.database.load_reference_data import load_reference_data


class BudgetVarianceTests(TestCase):
    def setUp(self):
        self.db = self.enterContext(closing(sqlite3.connect(":memory:")))
        self.db.execute("PRAGMA foreign_keys = ON")
        self.db.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
        load_reference_data(self.db)

    def test_detail_comparison(self):
        self.db.executemany(
            "INSERT INTO transactions VALUES (?, '2026-01-02', ?, ?, 'V001', 'Expense', ?, 'CARD')",
            [
                ("1", "OPS", "SOFTWARE", 70), ("2", "OPS", "SOFTWARE", 50),
                ("3", "OPS", "TRAVEL", 20), ("4", "FIN", "SOFTWARE", 25),
                ("5", "OPS", "SUPPLIES", 40),
            ],
        )
        self.db.executemany(
            "INSERT INTO monthly_budgets VALUES ('2026-01-01', ?, ?, ?)",
            [
                ("OPS", "SOFTWARE", 100), ("OPS", "TRAVEL", 0),
                ("FIN", "SOFTWARE", 25), ("FIN", "TRAVEL", 50),
            ],
        )
        detail = budget_comparisons(self.db)
        indexed = {(row["department_id"], row["category_id"]): row for row in detail}
        self.assertEqual(len(detail), 5)
        for key, expected in {
            ("OPS", "SOFTWARE"): (120, 20, Decimal(20), Decimal(120), "over budget"),
            ("OPS", "TRAVEL"): (20, 20, None, None, "over budget"),
            ("OPS", "SUPPLIES"): (40, None, None, None, "unbudgeted"),
            ("FIN", "SOFTWARE"): (25, 0, Decimal(0), Decimal(100), "on budget"),
            ("FIN", "TRAVEL"): (0, -50, Decimal(-100), Decimal(0), "under budget"),
        }.items():
            with self.subTest(key=key):
                row = indexed[key]
                self.assertEqual(tuple(row[field] for field in (
                    "actual_spend_minor", "variance_minor", "variance_pct", "utilization_pct", "status",
                )), expected)

        month, = rollup_budget_comparisons(detail, "month")
        self.assertEqual(month["actual_spend_minor"], 205)
        self.assertEqual(month["unbudgeted_actual_minor"], 40)
        self.assertEqual(month["budget_amount_minor"], 175)
        self.assertEqual(month["variance_minor"], -10)
        self.assertEqual(month["variance_pct"], Decimal(-1000) / 175)
        self.assertEqual(month["utilization_pct"], Decimal(16500) / 175)
        for dimension in ("department_id", "category_id"):
            summary = rollup_budget_comparisons(detail, dimension)
            self.assertEqual(sum(row["actual_spend_minor"] for row in summary), 205)

    def test_empty_database(self):
        self.assertEqual(budget_comparisons(self.db), [])
        self.assertEqual(rollup_budget_comparisons([], "month"), [])
