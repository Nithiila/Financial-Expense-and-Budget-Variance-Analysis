from decimal import Decimal
from unittest import TestCase

from src.analytics.outlier_review import ReviewRules, flag_transactions


def transaction(identifier, amount, *, day="2026-01-01", category="SOFTWARE",
                department="OPS", description="Subscription"):
    return {
        "transaction_id": identifier,
        "transaction_date": day,
        "department_id": department,
        "category_id": category,
        "vendor_id": "V001",
        "description": description,
        "amount_minor": amount,
        "payment_method": "CARD",
    }


class OutlierReviewTests(TestCase):
    def test_large_amount_uses_peers_and_configurable_thresholds(self):
        rows = [transaction(str(i), 1000 + i) for i in range(5)]
        rows.append(transaction("large", 10_000, day="2026-02-01"))
        flagged = flag_transactions(rows)
        self.assertEqual([row["transaction_id"] for row in flagged], ["large"])
        self.assertEqual(len(flagged[0]["review_reasons"]), 2)
        self.assertIn("category peer median", flagged[0]["review_reasons"][0])
        strict = ReviewRules(category_multiple=Decimal(20), department_multiple=Decimal(20))
        self.assertEqual(flag_transactions(rows, strict), [])
        self.assertNotIn("review_flag", rows[-1])

    def test_duplicate_like_marks_both_records_and_normalizes_description(self):
        rows = [
            transaction("a", 500, description="  Monthly  Subscription "),
            transaction("b", 500, day="2026-01-03", description="monthly subscription"),
            transaction("c", 500, day="2026-01-04", category="TRAVEL"),
        ]
        flagged = flag_transactions(rows)
        self.assertEqual([row["transaction_id"] for row in flagged], ["a", "b"])
        self.assertIn("b", flagged[0]["review_reasons"][0])
        self.assertIn("a", flagged[1]["review_reasons"][0])
        self.assertEqual(flag_transactions(rows, ReviewRules(duplicate_window_days=1)), [])

    def test_sparse_empty_and_invalid_config(self):
        self.assertEqual(flag_transactions([]), [])
        self.assertEqual(flag_transactions([transaction("only", 1_000_000)]), [])
        with self.assertRaises(ValueError):
            ReviewRules(minimum_peer_count=0)
