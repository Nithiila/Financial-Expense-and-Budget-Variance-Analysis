"""Initialize the SQLite schema for the synthetic expense datasets."""

import argparse
import sqlite3
from pathlib import Path

from src.database.connection import initialize_database


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--db-path", type=Path, help="Override FINANCE_DB_PATH and the project default."
    )
    args = parser.parse_args()
    try:
        database_path = initialize_database(args.db_path)
    except (OSError, sqlite3.Error) as error:
        parser.exit(1, f"Database initialization failed: {error}\n")
    print(f"Initialized SQLite schema at {database_path}")


if __name__ == "__main__":
    main()
