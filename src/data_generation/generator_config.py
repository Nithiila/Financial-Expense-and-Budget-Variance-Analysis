from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class GeneratorConfig:
    seed: int = 42
    start_month: date = date(2026, 1, 1)
    months: int = 12
    transactions: int = 2400
    unusual_rate: float = 0.01

    def __post_init__(self):
        if self.seed < 0 or self.months < 1 or self.transactions < 1:
            raise ValueError("Use a nonnegative seed and positive month and transaction counts.")
        if self.start_month.day != 1:
            raise ValueError("Start month must be the first day of a calendar month.")
        if not 0 <= self.unusual_rate <= 1:
            raise ValueError("Unusual rate must be between 0 and 1.")


DEPARTMENT_WEIGHTS = {"OPS": 0.35, "FIN": 0.15, "ENG": 0.30, "MKT": 0.20}
PAYMENT_WEIGHTS = {"CARD": 0.65, "TRANSFER": 0.27, "CHECK": 0.05, "CASH": 0.03}


@dataclass(frozen=True)
class ExpenseProfile:
    vendor_id: str
    description: str
    median_amount: int
    weight: float


CATEGORIES = {
    "SOFTWARE": ExpenseProfile("V001", "Software subscription", 180, 0.32),
    "SUPPLIES": ExpenseProfile("V002", "Office supplies order", 45, 0.34),
    "TRAVEL": ExpenseProfile("V003", "Business travel booking", 420, 0.20),
    "SERVICES": ExpenseProfile("V004", "Professional services invoice", 850, 0.14),
}
