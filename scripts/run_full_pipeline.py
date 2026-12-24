"""Run synthetic data generation through validation, SQLite, Excel, and charts."""

import argparse
import subprocess
import sys
from datetime import date
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def first_of_month(value):
    try:
        month = date.fromisoformat(value)
    except ValueError as error:
        raise argparse.ArgumentTypeError("Expected a month as YYYY-MM-01.") from error
    if month.day != 1 or month.isoformat() != value:
        raise argparse.ArgumentTypeError("Expected a month as YYYY-MM-01.")
    return value


def workflow_commands(data_dir, db_path, report_month, report_path, figures_dir):
    """Return ordered commands so every stage uses the same input paths."""
    return [
        [sys.executable, "-m", "scripts.generate_synthetic_data", "--output-dir", str(data_dir)],
        [sys.executable, "-m", "scripts.validate_datasets", "--input-dir", str(data_dir)],
        [sys.executable, "-m", "scripts.load_database", "--input-dir", str(data_dir), "--db-path", str(db_path)],
        [sys.executable, "-m", "scripts.generate_monthly_report", report_month,
         "--db-path", str(db_path), "--output", str(report_path)],
        [sys.executable, "-m", "scripts.generate_report_figures",
         "--db-path", str(db_path), "--output-dir", str(figures_dir)],
    ]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report-month", type=first_of_month, default="2026-06-01")
    parser.add_argument("--data-dir", type=Path, default=ROOT / "data" / "raw")
    parser.add_argument("--db-path", type=Path, default=ROOT / "data" / "database" / "finance_analysis.db")
    parser.add_argument("--report-path", type=Path)
    parser.add_argument("--figures-dir", type=Path, default=ROOT / "reports" / "figures")
    args = parser.parse_args(argv)
    report_path = args.report_path or ROOT / "reports" / "exports" / "excel" / f"expense_report_{args.report_month[:7]}.xlsx"
    for command in workflow_commands(args.data_dir, args.db_path, args.report_month, report_path, args.figures_dir):
        print(f"Running {command[2]}...", flush=True)
        try:
            subprocess.run(command, cwd=ROOT, check=True)
        except subprocess.CalledProcessError as error:
            print(f"Pipeline stopped at {command[2]} (exit code {error.returncode}).", file=sys.stderr)
            return error.returncode
    print(f"Pipeline complete. Workbook: {report_path}")
    print(f"Figures: {args.figures_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
