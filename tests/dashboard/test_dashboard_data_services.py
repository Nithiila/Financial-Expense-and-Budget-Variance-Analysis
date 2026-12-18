import csv
from io import BytesIO, StringIO
from unittest import TestCase

from openpyxl import load_workbook

from app.services.report_service import (
    review_transactions, transaction_csv_bytes, transaction_excel_bytes,
)


def transaction(identifier, amount, day, vendor="V001", description="Subscription"):
    return {
        "transaction_id": identifier,
        "transaction_date": day,
        "department_id": "OPS",
        "category_id": "SOFTWARE",
        "vendor_id": vendor,
        "description": description,
        "amount_minor": amount,
        "payment_method": "CARD",
    }


class TransactionReviewTests(TestCase):
    def test_review_filters_and_export_match_visible_rows(self):
        all_rows = [
            transaction(str(number), 1000 + number, "2026-01-01")
            for number in range(5)
        ] + [
            transaction("large", 100_000, "2026-02-01", description="Large item"),
            transaction("other", 500, "2026-02-02", vendor="V002"),
        ]
        rows = review_transactions(
            all_rows, all_rows, start_date="2026-02-01", end_date="2026-02-28",
            vendors=("V001",), review_status="Flagged", search="large",
            sort_by="Amount", descending=True,
        )
        self.assertEqual([row["transaction_id"] for row in rows], ["large"])
        self.assertEqual(rows[0]["review_status"], "Flagged")
        self.assertIn("category peer median", rows[0]["review_reasons"])

        csv_rows = list(csv.DictReader(StringIO(transaction_csv_bytes(rows).decode("utf-8-sig"))))
        self.assertEqual(len(csv_rows), 1)
        self.assertEqual(csv_rows[0]["amount"], "1000.00")
        self.assertEqual(csv_rows[0]["review_reasons"], rows[0]["review_reasons"])
        workbook = load_workbook(BytesIO(transaction_excel_bytes(rows)))
        sheet = workbook.active
        self.assertEqual(sheet["A2"].value, "large")
        self.assertEqual(sheet["G2"].value, 1000)
        self.assertEqual(sheet["J2"].value, rows[0]["review_reasons"])
        self.assertEqual(sheet.auto_filter.ref, sheet.dimensions)
        self.assertEqual(sheet.freeze_panes, "B2")

    def test_empty_selection_and_exported_text(self):
        all_rows = [transaction("1", 500, "2026-01-01", description="=1+1")]
        rows = review_transactions(
            all_rows, all_rows, start_date="2026-01-01", end_date="2026-01-31",
            vendors=("V001",), review_status="Unflagged",
        )
        self.assertEqual(len(rows), 1)
        self.assertEqual(
            review_transactions(
                all_rows, all_rows, start_date="2026-01-01", end_date="2026-01-31",
                vendors=(), review_status="All",
            ),
            [],
        )
        sheet = load_workbook(BytesIO(transaction_excel_bytes(rows))).active
        self.assertEqual(sheet["F2"].value, "'=1+1")
        self.assertEqual(sheet["F2"].data_type, "s")
