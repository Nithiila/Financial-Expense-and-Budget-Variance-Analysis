"""Shared formatting for the monthly Excel report."""

from datetime import date
from decimal import Decimal

from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter


HEADER_FILL = PatternFill("solid", fgColor="17324D")
HEADER_FONT = Font(name="Aptos", color="FFFFFF", bold=True)
BAD_FILL = PatternFill("solid", fgColor="FCE8E6")
GOOD_FILL = PatternFill("solid", fgColor="E4F2E8")
MONEY_FORMAT = '#,##0.00;[Red](#,##0.00);–'
PERCENT_FORMAT = '0.0%;[Red](0.0%);–'


def as_money(minor):
    return float(Decimal(minor) / 100) if minor is not None else None


def as_percentage(value, *, points=False):
    if value is None:
        return None
    return float(Decimal(value) / 100 if points else value)


def format_sheet(sheet, money_columns=(), percent_columns=(), variance_column=None, status_column=None):
    sheet.freeze_panes = "B2"
    sheet.sheet_view.showGridLines = False
    sheet.auto_filter.ref = sheet.dimensions
    sheet.row_dimensions[1].height = 27
    for cell in sheet[1]:
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(vertical="center", wrap_text=True)

    for column in sheet.columns:
        letter = get_column_letter(column[0].column)
        width = max(len(str(cell.value or "")) for cell in column)
        sheet.column_dimensions[letter].width = min(max(width + 3, 15), 65)
        for cell in column[1:]:
            cell.font = Font(name="Aptos", size=10)
            if cell.column in money_columns:
                cell.number_format = MONEY_FORMAT
            elif cell.column in percent_columns:
                cell.number_format = PERCENT_FORMAT
            elif isinstance(cell.value, date):
                cell.number_format = "yyyy-mm-dd"

    if sheet.max_row < 2:
        return
    if variance_column is not None:
        letter = get_column_letter(variance_column)
        region = f"{letter}2:{letter}{sheet.max_row}"
        sheet.conditional_formatting.add(
            region, CellIsRule(operator="greaterThan", formula=["0"], fill=BAD_FILL)
        )
        sheet.conditional_formatting.add(
            region, CellIsRule(operator="lessThan", formula=["0"], fill=GOOD_FILL)
        )
    if status_column is not None:
        letter = get_column_letter(status_column)
        region = f"{letter}2:{letter}{sheet.max_row}"
        sheet.conditional_formatting.add(
            region, CellIsRule(operator="equal", formula=['"over budget"'], fill=BAD_FILL)
        )
        sheet.conditional_formatting.add(
            region, CellIsRule(operator="equal", formula=['"under budget"'], fill=GOOD_FILL)
        )
