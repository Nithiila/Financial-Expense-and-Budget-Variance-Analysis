import numpy as np
import pandas as pd

from .generator_config import CATEGORIES, DEPARTMENT_WEIGHTS, PAYMENT_WEIGHTS


def generate_transactions(config, months, rng):
    count = config.transactions
    periods = months[rng.integers(len(months), size=count)]
    day_offsets = rng.integers(periods.days_in_month)
    dates = periods.to_timestamp() + pd.to_timedelta(day_offsets, unit="D")
    categories = rng.choice(
        list(CATEGORIES), count, p=[profile.weight for profile in CATEGORIES.values()]
    )
    profiles = [CATEGORIES[category] for category in categories]
    medians = np.array([profile.median_amount for profile in profiles])
    amounts = medians * rng.lognormal(mean=0, sigma=0.65, size=count)
    unusual_count = round(count * config.unusual_rate)
    unusual = rng.choice(count, size=unusual_count, replace=False)
    amounts[unusual] *= rng.uniform(8, 15, size=unusual_count)
    minor_units = np.maximum(1, np.rint(amounts * 100).astype(np.int64))

    records = pd.DataFrame({
        "transaction_id": [f"TXN-{number:06d}" for number in range(1, count + 1)],
        "transaction_date": dates.strftime("%Y-%m-%d"),
        "department_id": rng.choice(list(DEPARTMENT_WEIGHTS), count, p=list(DEPARTMENT_WEIGHTS.values())),
        "category_id": categories,
        "vendor_id": [profile.vendor_id for profile in profiles],
        "description": [profile.description for profile in profiles],
        "amount": minor_units / 100,
        "payment_method": rng.choice(list(PAYMENT_WEIGHTS), count, p=list(PAYMENT_WEIGHTS.values())),
    })
    return records.sort_values(["transaction_date", "transaction_id"], ignore_index=True)
