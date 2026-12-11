"""Generate a formatted monthly expense workbook from SQLite analytics."""

from contextlib import closing
from datetime import date
from pathlib import Path

from openpyxl import Workbook

from src.database.connection import connect_database

from .report_data import report_data
from .workbook_formatting import as_money, as_percentage, format_sheet


def _budget_sheet(workbook, title, key, rows):
    sheet = workbook.create_sheet(title)
    sheet.append([key.replace("_", " ").title(), "Actual spend", "Budgeted actual",
                  "Unbudgeted actual", "Budget", "Variance", "Variance %", "Utilization", "Status"])
    for row in rows:
        sheet.append([
            row[key], as_money(row["actual_spend_minor"]),
            as_money(row["budgeted_actual_minor"]), as_money(row["unbudgeted_actual_minor"]),
            as_money(row["budget_amount_minor"]), as_money(row["variance_minor"]),
            as_percentage(row["variance_pct"], points=True),
            as_percentage(row["utilization_pct"], points=True), row["status"],
        ])
    format_sheet(sheet, money_columns=(2, 3, 4, 5, 6), percent_columns=(7, 8),
                 variance_column=6, status_column=9)


def create_monthly_report(connection, month):
    data = report_data(connection, month)
    workbook = Workbook()
    summary = workbook.active
    summary.title = "Overview"
    summary.append(["Metric", "Value"])
    overview = data["summary"]
    summary_rows = [
        ("Reporting month", date.fromisoformat(month), None),
        ("Total actual spend", as_money(overview["actual_spend_minor"]), "money"),
        ("Transaction count", overview["transaction_count"], None),
        ("Average transaction", as_money(overview["average_amount_minor"]), "money"),
        ("Median transaction", as_money(overview["median_amount_minor"]), "money"),
        ("Budgeted actual", as_money(overview["budgeted_actual_minor"]), "money"),
        ("Unbudgeted actual", as_money(overview["unbudgeted_actual_minor"]), "money"),
        ("Budget", as_money(overview["budget_amount_minor"]), "money"),
        ("Variance", as_money(overview["variance_minor"]), "money"),
        ("Variance %", as_percentage(overview["variance_pct"]), "percent"),
        ("Utilization", as_percentage(overview["utilization_pct"]), "percent"),
        ("Change from prior month", as_money(overview["mom_change_minor"]), "money"),
        ("Change from prior month %", as_percentage(overview["mom_change_pct"]), "percent"),
        ("Flagged transactions", len(data["flagged"]), None),
    ]
    for label, value, kind in summary_rows:
        summary.append([label, value])
        if kind == "money":
            summary.cell(summary.max_row, 2).number_format = '#,##0.00;[Red](#,##0.00);–'
        elif kind == "percent":
            summary.cell(summary.max_row, 2).number_format = '0.0%;[Red](0.0%);–'
    format_sheet(summary)
    _budget_sheet(workbook, "Departments", "department_id", data["departments"])
    _budget_sheet(workbook, "Categories", "category_id", data["categories"])

    trends = workbook.create_sheet("Monthly trend")
    trends.append(["Month", "Actual spend", "Change", "Change %", "Cumulative spend"])
    for row in data["trends"]:
        trends.append([
            date.fromisoformat(row["month"]), as_money(row["actual_spend_minor"]),
            as_money(row["mom_change_minor"]),
            as_percentage(row["mom_change_pct"], points=True),
            as_money(row["cumulative_spend_minor"]),
        ])
    format_sheet(trends, money_columns=(2, 3, 5), percent_columns=(4,))

    flagged = workbook.create_sheet("Review candidates")
    flagged.append(["ID", "Date", "Department", "Category", "Vendor", "Description",
                    "Amount", "Payment method", "Review reason"])
    for row in data["flagged"]:
        flagged.append([
            row["transaction_id"], date.fromisoformat(row["transaction_date"]),
            row["department_id"], row["category_id"], row["vendor_id"],
            row["description"], as_money(row["amount_minor"]),
            row["payment_method"], " | ".join(row["review_reasons"]),
        ])
    format_sheet(flagged, money_columns=(7,))
    return workbook


def save_monthly_report(month, output_path, database_path=None):
    output = Path(output_path)
    with closing(connect_database(database_path)) as connection:
        workbook = create_monthly_report(connection, month)
    output.parent.mkdir(parents=True, exist_ok=True)
    workbook.save(output)
    return output
