"""Load validated synthetic CSVs into SQLite."""

import argparse
import sqlite3
from pathlib import Path

from src.database.database_utils import load_datasets


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir", type=Path, default=Path(__file__).resolve().parents[1] / "data" / "raw")
    parser.add_argument("--db-path", type=Path)
    args = parser.parse_args()
    try:
        counts = load_datasets(args.input_dir, args.db_path)
    except (OSError, ValueError, OverflowError, sqlite3.Error) as error:
        parser.exit(1, f"Load failed: {error}\n")
    for table, count in counts.items():
        print(f"{table}: {count:,} SQLite rows match the validated CSV count")


if __name__ == "__main__":
    main()
