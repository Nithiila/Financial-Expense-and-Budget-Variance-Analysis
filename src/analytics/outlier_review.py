"""Transparent review indicators for validated synthetic transactions."""

from collections import defaultdict
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from statistics import median


@dataclass(frozen=True)
class ReviewRules:
    """Thresholds use integer minor units and positive multipliers."""

    category_multiple: Decimal = Decimal("8")
    department_multiple: Decimal = Decimal("8")
    minimum_peer_count: int = 5
    minimum_amount_minor: int = 10_000
    duplicate_window_days: int = 2

    def __post_init__(self):
        if self.category_multiple <= 0 or self.department_multiple <= 0:
            raise ValueError("Reference multipliers must be positive.")
        if self.minimum_peer_count < 1 or self.minimum_amount_minor < 0:
            raise ValueError("Peer count must be positive and minimum amount nonnegative.")
        if self.duplicate_window_days < 0:
            raise ValueError("Duplicate window cannot be negative.")


def _normalize_description(value):
    return " ".join(value.casefold().split())


def flag_transactions(records, rules=None):
    """Return candidate copies with review flags and human-readable reasons.

    Category and department medians exclude the transaction being assessed.
    Duplicate-like groups share department, category, vendor, normalized
    description, payment method, and exact amount within the configured window.
    """
    rules = rules or ReviewRules()
    rows = list(records)
    category_amounts = defaultdict(list)
    department_amounts = defaultdict(list)
    duplicate_groups = defaultdict(list)

    for position, row in enumerate(rows):
        amount = row["amount_minor"]
        category_amounts[row["category_id"]].append((position, amount))
        department_amounts[row["department_id"]].append((position, amount))
        duplicate_key = (
            row["department_id"], row["category_id"], row["vendor_id"],
            _normalize_description(row["description"]), row["payment_method"], amount,
        )
        duplicate_groups[duplicate_key].append((position, date.fromisoformat(row["transaction_date"])))

    duplicate_peers = defaultdict(set)
    for group in duplicate_groups.values():
        group.sort(key=lambda item: item[1])
        for left, (position, day) in enumerate(group):
            for other_position, other_day in group[left + 1:]:
                if (other_day - day).days > rules.duplicate_window_days:
                    break
                duplicate_peers[position].add(rows[other_position]["transaction_id"])
                duplicate_peers[other_position].add(rows[position]["transaction_id"])

    candidates = []
    for position, row in enumerate(rows):
        reasons = []
        amount = row["amount_minor"]
        for dimension, amounts, multiple in (
            ("category", category_amounts[row["category_id"]], rules.category_multiple),
            ("department", department_amounts[row["department_id"]], rules.department_multiple),
        ):
            peers = [value for other_position, value in amounts if other_position != position]
            if len(peers) >= rules.minimum_peer_count:
                reference = median(peers)
                if amount >= rules.minimum_amount_minor and amount > Decimal(reference) * multiple:
                    reasons.append(
                        f"Amount {amount} minor units exceeds {multiple} × the "
                        f"{dimension} peer median ({reference} minor units; {len(peers)} peers)."
                    )
        if duplicate_peers[position]:
            peers = ", ".join(sorted(duplicate_peers[position]))
            reasons.append(f"Possible duplicate of {peers} within {rules.duplicate_window_days} days.")
        if reasons:
            candidates.append({
                **dict(row), "review_flag": True,
                "review_reasons": reasons,
            })
    return candidates
