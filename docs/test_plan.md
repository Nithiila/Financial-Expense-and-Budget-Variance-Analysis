# Test plan

Run `python -m pytest -q` from the repository root after installing `requirements-lock.txt` with Python 3.12 (the lock file includes pytest).

| Area | Representative cases | Location |
| --- | --- | --- |
| Validation | Missing columns, invalid dates and amounts, duplicate transaction IDs and budget keys | `tests/unit/test_validation.py` |
| Expense KPIs | Counts, totals, averages, medians, grouped spending, empty input | `tests/unit/test_expense_metrics.py` |
| Budget variance | Budgeted and unbudgeted records, zero budgets, empty database | `tests/unit/test_budget_variance.py` |
| Trends | Missing months, year boundary, empty range, cumulative totals | `tests/unit/test_trends.py` |
| Review flags | Large transactions, duplicate-like records, sparse data | `tests/unit/test_outlier_review.py` |
| Reports and dashboard | Workbook values and formatting, filtered metrics, empty selections and exports | `tests/unit/test_excel_reporting.py`, `tests/dashboard/`, `tests/integration/test_reconciliation.py` |
| Load and reconciliation | Repeatable CSV load, row counts and minor-unit totals across CSV, SQLite, dashboard, and workbook | `tests/integration/test_database_load.py`, `tests/integration/test_reconciliation.py` |

The integration reconciliation fixture has January and March transactions, no February records, and a March zero-budget category. It loads the same files twice to catch duplicate insertion, then compares source totals, SQLite, dashboard metrics, and an Excel workbook generated from the database.
