from src.data_generation.generator_config import CATEGORIES, DEPARTMENT_WEIGHTS, PAYMENT_WEIGHTS

BUDGET_KEY = ("month", "department_id", "category_id")
BUDGET_COLUMNS = (*BUDGET_KEY, "budget_amount")
TRANSACTION_COLUMNS = (
    "transaction_id", "transaction_date", "department_id", "category_id",
    "vendor_id", "description", "amount", "payment_method",
)
REFERENCE_CODES = {
    "department_id": frozenset(DEPARTMENT_WEIGHTS),
    "category_id": frozenset(CATEGORIES),
    "vendor_id": frozenset(profile.vendor_id for profile in CATEGORIES.values()),
    "payment_method": frozenset(PAYMENT_WEIGHTS),
}
