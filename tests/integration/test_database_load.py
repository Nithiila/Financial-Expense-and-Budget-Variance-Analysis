from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from src.database.connection import connect_database
from src.database.database_utils import load_datasets


SQL = Path(__file__).resolve().parents[2] / "sql" / "analysis"


class DatabaseLoadTests(TestCase):
    def test_repeated_load_and_budget_comparison(self):
        with TemporaryDirectory() as temporary:
            root = Path(temporary)
            database = root / "test.db"
            transactions = root / "transactions.csv"
            transactions.write_text(
                "transaction_id,transaction_date,department_id,category_id,vendor_id,description,amount,payment_method\n"
                "001,2026-01-01,OPS,SOFTWARE,V001,Test,10.01,CARD\n"
                "002,2026-01-02,OPS,SOFTWARE,V001,Test,20.02,CARD\n"
                "003,2026-02-01,OPS,SOFTWARE,V001,Test,5.00,CARD\n",
                encoding="utf-8",
            )
            budgets = root / "monthly_budgets.csv"
            budgets.write_text(
                "month,department_id,category_id,budget_amount\n"
                "2026-01-01,OPS,SOFTWARE,0.00\n"
                "2026-03-01,OPS,SOFTWARE,20.00\n",
                encoding="utf-8",
            )
            for _ in range(2):
                self.assertEqual(load_datasets(root, database), {"transactions": 3, "monthly_budgets": 2})

            # The first table would be updated before the budget count mismatch.
            transactions.write_text(transactions.read_text(encoding="utf-8").replace("10.01", "11.01"), encoding="utf-8")
            budgets.write_text(budgets.read_text(encoding="utf-8").replace("2026-03-01,OPS,SOFTWARE,20.00\n", ""), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "monthly_budgets"):
                load_datasets(root, database)

            with closing(connect_database(database)) as db:
                for name in ("monthly_expense_summary", "department_spending", "category_spending"):
                    rows = db.execute((SQL / f"{name}.sql").read_text(encoding="utf-8")).fetchall()
                    self.assertEqual(sum(row["transaction_count"] for row in rows), 3)
                    self.assertEqual(sum(row["actual_spend_minor"] for row in rows), 3503)
                rows = db.execute((SQL / "budget_variance.sql").read_text(encoding="utf-8")).fetchall()
                self.assertEqual([tuple(row) for row in rows], [
                    ("2026-01-01", "OPS", "SOFTWARE", 3003, 0, 3003),
                    ("2026-02-01", "OPS", "SOFTWARE", 500, None, None),
                    ("2026-03-01", "OPS", "SOFTWARE", 0, 2000, -2000),
                ])
