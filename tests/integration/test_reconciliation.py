"""End-to-end checks across CSV, SQLite, dashboard metrics, and Excel."""

import csv
from contextlib import closing
from decimal import Decimal
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from openpyxl import load_workbook

from app.services.analytics_service import dashboard_metrics
from app.services.data_service import load_dashboard_data
from app.services.filter_service import DashboardFilters
from src.database.connection import connect_database
from src.database.database_utils import load_datasets
from src.reporting.excel_report import create_monthly_report
from src.analytics.monthly_trends import monthly_spending


class ReconciliationTests(TestCase):
    def test_csv_database_dashboard_and_workbook_agree(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            transactions = root / "transactions.csv"
            budgets = root / "monthly_budgets.csv"
            transactions.write_text(
                "transaction_id,transaction_date,department_id,category_id,vendor_id,description,amount,payment_method\n"
                "t1,2026-01-10,OPS,SOFTWARE,V001,January,10.00,CARD\n"
                "t2,2026-03-10,OPS,SOFTWARE,V001,March,25.50,CARD\n"
                "t3,2026-03-12,OPS,TRAVEL,V001,Travel,4.50,CARD\n",
                encoding="utf-8",
            )
            budgets.write_text(
                "month,department_id,category_id,budget_amount\n"
                "2026-01-01,OPS,SOFTWARE,10.00\n"
                "2026-03-01,OPS,SOFTWARE,20.00\n"
                "2026-03-01,OPS,TRAVEL,0.00\n",
                encoding="utf-8",
            )
            source_rows = list(csv.DictReader(transactions.open(encoding="utf-8", newline="")))
            source_minor = sum(int(Decimal(row["amount"]) * 100) for row in source_rows)
            database = root / "finance.db"
            self.assertEqual(load_datasets(root, database)["transactions"], len(source_rows))
            self.assertEqual(load_datasets(root, database)["transactions"], len(source_rows))

            with closing(connect_database(database)) as connection:
                count, database_minor = connection.execute(
                    "SELECT COUNT(*), SUM(amount_minor) FROM transactions"
                ).fetchone()
                self.assertEqual((count, database_minor), (len(source_rows), source_minor))
                workbook = create_monthly_report(connection, "2026-03-01")
                buffer = BytesIO()
                workbook.save(buffer)
                buffer.seek(0)
                overview = {
                    key: value for key, value in load_workbook(buffer)["Overview"].iter_rows(
                        min_row=2, values_only=True
                    )
                }

            rows, comparisons = load_dashboard_data(database)
            filters = DashboardFilters("2026-03-01", "2026-03-01", ("OPS",), ("SOFTWARE", "TRAVEL"))
            metrics = dashboard_metrics(rows, comparisons, filters)
            self.assertEqual(metrics["summary"]["actual_spend_minor"], 3000)
            self.assertEqual(overview["Total actual spend"], 30)
            self.assertEqual(metrics["budget_amount_minor"], 2000)
            self.assertEqual(overview["Budget"], 20)
            self.assertEqual(metrics["variance_minor"], 1000)
            self.assertEqual(overview["Variance"], 10)
            self.assertEqual(metrics["budgeted_actual_minor"], 3000)
            self.assertEqual(overview["Unbudgeted actual"], 0)
            self.assertEqual(overview["Transaction count"], 2)
            self.assertEqual([row["actual_spend_minor"] for row in monthly_spending(
                rows, start_month="2026-01-01", end_month="2026-03-01"
            )], [1000, 0, 3000])
            self.assertEqual([row[1] for row in workbook["Monthly trend"].iter_rows(
                min_row=2, values_only=True
            )], [10, 0, 30])

            empty = dashboard_metrics(rows, comparisons, DashboardFilters(
                "2026-04-01", "2026-04-01", ("OPS",), ("SOFTWARE", "TRAVEL")
            ))
            self.assertEqual(empty["summary"]["actual_spend_minor"], 0)
            self.assertEqual(empty["budget_amount_minor"], None)
            self.assertEqual(empty["trend"][0]["actual_spend_minor"], 0)
