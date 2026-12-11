"""Generate one month's formatted Excel expense report."""

import argparse
import sqlite3
from pathlib import Path

from src.reporting.excel_report import save_monthly_report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("month", help="Reporting month as YYYY-MM-01")
    parser.add_argument("--db-path", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    output = args.output or (
        Path(__file__).resolve().parents[1] / "reports" / "exports" / "excel"
        / f"expense_report_{args.month[:7]}.xlsx"
    )
    try:
        result = save_monthly_report(args.month, output, args.db_path)
    except (OSError, ValueError, sqlite3.Error) as error:
        parser.exit(1, f"Report generation failed: {error}\n")
    print(f"Wrote {result}")


if __name__ == "__main__":
    main()
