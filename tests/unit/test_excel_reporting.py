from contextlib import closing
from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from openpyxl import load_workbook

from src.database.connection import connect_database, initialize_database
from src.database.load_reference_data import load_reference_data
from src.reporting.excel_report import save_monthly_report


class MonthlyExcelReportTests(TestCase):
    def test_saved_workbook_reconciles_and_formats(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            database = initialize_database(root / "report.db")
            with closing(connect_database(database)) as connection, connection:
                load_reference_data(connection)
                connection.executemany(
                    "INSERT INTO transactions VALUES (?, ?, 'OPS', ?, 'V001', 'Test', ?, 'CARD')",
                    [
                        ("prior", "2026-01-02", "SOFTWARE", 1000),
                        ("current", "2026-02-02", "SOFTWARE", 2000),
                        ("unbudgeted", "2026-02-03", "TRAVEL", 500),
                    ],
                )
                connection.executemany(
                    "INSERT INTO monthly_budgets VALUES (?, 'OPS', 'SOFTWARE', ?)",
                    [("2026-01-01", 1000), ("2026-02-01", 1500)],
                )
            output = root / "monthly.xlsx"
            save_monthly_report("2026-02-01", output, database)
            workbook = load_workbook(output)
            self.assertEqual(workbook.sheetnames, [
                "Overview", "Departments", "Categories", "Monthly trend", "Review candidates"
            ])
            overview = {
                row[0]: row[1] for row in workbook["Overview"].iter_rows(min_row=2, values_only=True)
            }
            self.assertEqual(overview["Total actual spend"], 25)
            self.assertEqual(overview["Budgeted actual"], 20)
            self.assertEqual(overview["Unbudgeted actual"], 5)
            self.assertEqual(overview["Budget"], 15)
            self.assertEqual(overview["Variance"], 5)
            self.assertAlmostEqual(overview["Variance %"], 1 / 3)
            self.assertEqual(overview["Change from prior month"], 15)
            self.assertEqual(overview["Flagged transactions"], 0)
            self.assertEqual(workbook["Monthly trend"].max_row, 3)
            self.assertEqual(workbook["Monthly trend"]["E3"].value, 35)
            self.assertEqual(workbook["Categories"]["I3"].value, "unbudgeted")
            for sheet in workbook:
                self.assertEqual(sheet.freeze_panes, "B2")
                self.assertEqual(sheet.auto_filter.ref, sheet.dimensions)
            self.assertTrue(workbook["Departments"].conditional_formatting)
            self.assertEqual(workbook["Overview"]["B2"].value, datetime(2026, 2, 1))

    def test_invalid_month(self):
        with TemporaryDirectory() as directory:
            database = initialize_database(Path(directory) / "report.db")
            with self.assertRaises(ValueError):
                save_monthly_report("2026-02-02", Path(directory) / "bad.xlsx", database)
