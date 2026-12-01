import csv
import re
from collections import Counter
from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal
from pathlib import Path

from src.data_generation.generator_config import CATEGORIES

from .schema_definitions import BUDGET_COLUMNS, BUDGET_KEY, REFERENCE_CODES, TRANSACTION_COLUMNS


@dataclass(frozen=True)
class Issue:
    severity: str
    row: int | None
    column: str
    message: str


@dataclass
class ValidationResult:
    dataset: str
    total_records: int = 0
    valid_records: list[dict[str, str]] = field(default_factory=list)
    issues: list[Issue] = field(default_factory=list)

    @property
    def has_errors(self):
        return any(issue.severity == "error" for issue in self.issues)


def validate_transactions(path):
    return _validate(Path(path), "Transactions", TRANSACTION_COLUMNS, ("transaction_id",))


def validate_budgets(path):
    return _validate(Path(path), "Monthly budgets", BUDGET_COLUMNS, BUDGET_KEY)


def _validate(path, dataset, columns, key):
    result = ValidationResult(dataset)
    records = []
    try:
        with path.open(newline="", encoding="utf-8-sig") as stream:
            reader = csv.reader(stream, strict=True)
            header = next(reader, [])
            missing = sorted(set(columns) - set(header))
            if missing:
                result.issues.append(Issue("error", None, "header", "Missing columns: " + ", ".join(missing)))
            if len(set(header)) != len(header):
                result.issues.append(Issue("error", None, "header", "Duplicate column names."))
            for row, values in enumerate(reader, start=2):
                result.total_records += 1
                if len(values) != len(header):
                    result.issues.append(Issue("error", row, "record", "Wrong number of fields."))
                else:
                    records.append((row, dict(zip(header, (value.strip() for value in values)))))
    except (OSError, UnicodeError, csv.Error) as error:
        result.issues.append(Issue("error", None, "file", f"Cannot read CSV ({type(error).__name__})."))
    if any(issue.row is None for issue in result.issues):
        return result
    if not result.total_records:
        result.issues.append(Issue("warning", None, "file", "No data records."))

    keys = Counter(tuple(record[column] for column in key) for _, record in records)
    for row, record in records:
        issues = _check_record(row, record, columns)
        values = tuple(record[column] for column in key)
        if all(values) and keys[values] > 1:
            issues.append(Issue("error", row, ", ".join(key), "Duplicate key."))
        if not any(issue.severity == "error" for issue in issues):
            result.valid_records.append({column: record[column] for column in columns})
        result.issues.extend(issues)
    return result


def _check_record(row, record, columns):
    issues = []
    for column in columns:
        value = record[column]
        if not value:
            issues.append(Issue("error", row, column, "Required value is missing."))
        elif column in REFERENCE_CODES and value not in REFERENCE_CODES[column]:
            issues.append(Issue("error", row, column, "Unknown reference code."))
    date_column = "transaction_date" if "transaction_date" in columns else "month"
    if record[date_column]:
        try:
            value = record[date_column]
            if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
                raise ValueError
            if date.fromisoformat(value).day != 1 and date_column == "month":
                raise ValueError
        except ValueError:
            message = "Expected a valid YYYY-MM-DD date."
            if date_column == "month":
                message = "Expected the first day of a calendar month (YYYY-MM-01)."
            issues.append(Issue("error", row, date_column, message))

    amount_column = "amount" if date_column == "transaction_date" else "budget_amount"
    value = record[amount_column]
    if not value:
        return issues
    if not re.fullmatch(r"-?[0-9]+(?:\.[0-9]{1,2})?", value):
        issues.append(Issue("error", row, amount_column, "Expected a plain decimal with up to two decimal places."))
        return issues

    amount = Decimal(value)
    profile = CATEGORIES.get(record["category_id"])
    if amount < 0 or (amount == 0 and amount_column == "amount"):
        issues.append(Issue("error", row, amount_column, "Expected a positive expense or a nonnegative budget, as applicable."))
    elif amount_column == "amount" and profile and amount > 8 * profile.median_amount:
        issues.append(Issue("warning", row, amount_column, "Expense exceeds eight times its synthetic category median."))
    elif amount_column == "budget_amount" and amount > 50_000:
        issues.append(Issue("warning", row, amount_column, "Budget exceeds 50,000 reporting currency units."))
    return issues
