"""Generate synthetic datasets with python -m scripts.generate_synthetic_data."""

import argparse
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

from src.data_generation.generate_budgets import generate_budgets
from src.data_generation.generate_transactions import generate_transactions
from src.data_generation.generator_config import GeneratorConfig


def main():
    defaults = GeneratorConfig()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=defaults.seed)
    parser.add_argument("--start-month", type=date.fromisoformat, default=defaults.start_month)
    parser.add_argument("--months", type=int, default=defaults.months)
    parser.add_argument("--transactions", type=int, default=defaults.transactions)
    parser.add_argument("--unusual-rate", type=float, default=defaults.unusual_rate)
    parser.add_argument(
        "--output-dir", type=Path,
        default=Path(__file__).resolve().parents[1] / "data" / "raw",
    )
    args = parser.parse_args()
    try:
        config = GeneratorConfig(
            args.seed, args.start_month, args.months, args.transactions, args.unusual_rate
        )
        months = pd.period_range(config.start_month, periods=config.months, freq="M")
        rng = np.random.default_rng(config.seed)
        transactions = generate_transactions(config, months, rng)
        budgets = generate_budgets(config, months, transactions, rng)
    except (ValueError, OverflowError) as error:
        parser.error(str(error))

    args.output_dir.mkdir(parents=True, exist_ok=True)
    for filename, frame in (
        ("transactions.csv", transactions), ("monthly_budgets.csv", budgets),
    ):
        destination = args.output_dir / filename
        frame.to_csv(destination, index=False, float_format="%.2f", lineterminator="\n")
        print(f"Wrote {len(frame):,} rows to {destination}")


if __name__ == "__main__":
    main()
