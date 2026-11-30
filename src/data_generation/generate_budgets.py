import pandas as pd

from .generator_config import CATEGORIES, DEPARTMENT_WEIGHTS


def generate_budgets(config, months, transactions, rng):
    keys = ["month", "department_id", "category_id"]
    budget = pd.MultiIndex.from_product(
        [months.to_timestamp().strftime("%Y-%m-%d"), DEPARTMENT_WEIGHTS, CATEGORIES],
        names=keys,
    ).to_frame(index=False)
    typical_spend = {
        category: profile.weight * profile.median_amount
        for category, profile in CATEGORIES.items()
    }
    expected = (
        config.transactions / config.months
        * budget["department_id"].map(DEPARTMENT_WEIGHTS)
        * budget["category_id"].map(typical_spend)
    )
    budget["budget_amount"] = (expected * rng.uniform(0.8, 1.5, len(budget))).round(2)
    # Use populated groups for zero and missing budgets, keeping a positive
    # allocation for another populated group when the dataset is very small.
    occupied = transactions.assign(
        month=transactions["transaction_date"].str[:7] + "-01"
    )[keys].drop_duplicates()
    occupied_indices = budget.index[
        pd.MultiIndex.from_frame(budget[keys]).isin(pd.MultiIndex.from_frame(occupied))
    ]
    if len(occupied_indices) >= 2:
        budget.loc[occupied_indices[0], "budget_amount"] = 0
    if len(occupied_indices) >= 3:
        budget = budget.drop(index=occupied_indices[1])
    return budget.reset_index(drop=True)
