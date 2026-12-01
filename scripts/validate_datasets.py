"""Validate synthetic expense and budget CSVs and write a Markdown quality report."""

import argparse
from pathlib import Path

from src.data_validation.validation import validate_budgets, validate_transactions
from src.data_validation.validation_report import render_report


def main():
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir", type=Path, default=root / "data" / "raw")
    parser.add_argument(
        "--report", type=Path, default=root / "reports" / "validation" / "data_quality_summary.md"
    )
    args = parser.parse_args()
    results = (
        validate_transactions(args.input_dir / "transactions.csv"),
        validate_budgets(args.input_dir / "monthly_budgets.csv"),
    )
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(render_report(results), encoding="utf-8")
    print(f"Wrote {args.report}")
    return int(any(result.has_errors for result in results))


if __name__ == "__main__":
    raise SystemExit(main())
