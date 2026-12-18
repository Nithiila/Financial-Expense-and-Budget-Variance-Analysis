"""Transaction review filters and in-memory exports."""

import csv
from contextlib import closing
from datetime import date
from io import BytesIO, StringIO

from openpyxl import Workbook

from src.analytics.outlier_review import flag_transactions
from src.database.connection import connect_database
from src.reporting.excel_report import create_monthly_report
from src.reporting.workbook_formatting import format_sheet


EXPORT_COLUMNS = (
    "transaction_id", "transaction_date", "department_id", "category_id",
    "vendor_id", "description", "amount", "payment_method",
    "review_status", "review_reasons",
)
SORT_FIELDS = {
    "Date": "transaction_date",
    "Amount": "amount_minor",
    "Department": "department_id",
    "Category": "category_id",
    "Vendor": "vendor_id",
    "Transaction ID": "transaction_id",
}


def review_transactions(
    all_transactions, selected_transactions, *, start_date, end_date,
    vendors, review_status="All", search="", sort_by="Date", descending=False,
):
    """Apply review controls after the shared month, department, and category filters."""
    if start_date > end_date:
        raise ValueError("Start date must be on or before end date.")
    if review_status not in ("All", "Flagged", "Unflagged"):
        raise ValueError("Unknown review status.")
    if sort_by not in SORT_FIELDS:
        raise ValueError("Unknown sort field.")

    flagged = {
        row["transaction_id"]: row["review_reasons"]
        for row in flag_transactions(all_transactions)
    }
    query = search.strip().casefold()
    records = []
    for row in selected_transactions:
        reasons = flagged.get(row["transaction_id"], [])
        status = "Flagged" if reasons else "Unflagged"
        searchable = (
            row["transaction_id"], row["description"], row["vendor_id"],
            row["department_id"], row["category_id"],
        )
        if (
            start_date <= row["transaction_date"] <= end_date
            and row["vendor_id"] in vendors
            and (review_status == "All" or review_status == status)
            and (not query or any(query in value.casefold() for value in searchable))
        ):
            records.append({
                **row,
                "review_status": status,
                "review_reasons": " | ".join(reasons),
            })
    records.sort(key=lambda row: row["transaction_id"])
    records.sort(key=lambda row: row[SORT_FIELDS[sort_by]], reverse=descending)
    return records


def _safe_text(value):
    """Keep exported text from becoming a spreadsheet formula."""
    return "'" + value if value and value[0] in "=+-@\t\r" else value


def _export_values(row):
    return (
        *(_safe_text(row[column]) for column in EXPORT_COLUMNS[:6]),
        row["amount_minor"] / 100,
        *(_safe_text(row[column]) for column in EXPORT_COLUMNS[7:]),
    )


def transaction_csv_bytes(records):
    output = StringIO(newline="")
    writer = csv.writer(output)
    writer.writerow(EXPORT_COLUMNS)
    for row in records:
        values = list(_export_values(row))
        values[6] = f'{row["amount_minor"] / 100:.2f}'
        writer.writerow(values)
    return output.getvalue().encode("utf-8-sig")


def transaction_excel_bytes(records):
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Transactions"
    sheet.append([column.replace("_", " ").title() for column in EXPORT_COLUMNS])
    for row in records:
        values = list(_export_values(row))
        values[1] = date.fromisoformat(row["transaction_date"])
        sheet.append(values)
    format_sheet(sheet, money_columns=(7,))
    output = BytesIO()
    workbook.save(output)
    return output.getvalue()


def monthly_report_bytes(month, database_path=None):
    """Generate the existing full-month Excel report for download."""
    with closing(connect_database(database_path)) as connection:
        workbook = create_monthly_report(connection, month)
    output = BytesIO()
    workbook.save(output)
    return output.getvalue()
