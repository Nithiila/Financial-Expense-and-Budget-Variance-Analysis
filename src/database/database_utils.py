from contextlib import closing
from decimal import Decimal
from pathlib import Path

from src.data_validation.validation import validate_budgets, validate_transactions

from .connection import connect_database, initialize_database
from .load_reference_data import load_reference_data


def _load_records(db, table, records, amount_column, key):
    if records:
        columns = tuple(records[0])
        sql_columns = tuple(f"{name}_minor" if name == amount_column else name for name in columns)
        placeholders = ", ".join("?" for _ in columns)
        updates = ", ".join(f"{name} = excluded.{name}" for name in sql_columns if name not in key)
        db.executemany(
            f"INSERT INTO {table} ({', '.join(sql_columns)}) VALUES ({placeholders}) "
            f"ON CONFLICT ({', '.join(key)}) DO UPDATE SET {updates}",
            (
                tuple(int(Decimal(row[name]) * 100) if name == amount_column else row[name] for name in columns)
                for row in records
            ),
        )
    count = db.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
    if count != len(records):
        raise ValueError(f"{table} has {count} rows for {len(records)} source records. Use a fresh database for a different set of keys.")
    return count


def load_datasets(input_dir, path=None):
    """Validate both files, then load and reconcile them in a single transaction."""
    input_dir = Path(input_dir)
    transactions = validate_transactions(input_dir / "transactions.csv")
    budgets = validate_budgets(input_dir / "monthly_budgets.csv")
    for result in (transactions, budgets):
        if result.has_errors:
            first = next(issue for issue in result.issues if issue.severity == "error")
            location = f"record {first.row}" if first.row is not None else "file"
            raise ValueError(f"{result.dataset}, {location}, {first.column}: {first.message}")

    database = initialize_database(path)
    with closing(connect_database(database)) as db, db:
        db.execute("BEGIN IMMEDIATE")
        load_reference_data(db)
        return {
            "transactions": _load_records(db, "transactions", transactions.valid_records, "amount", ("transaction_id",)),
            "monthly_budgets": _load_records(db, "monthly_budgets", budgets.valid_records, "budget_amount", ("month", "department_id", "category_id")),
        }
