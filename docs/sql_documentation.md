# SQLite load and analysis

Run `python -m scripts.load_database` from the repository root. The loader validates `transactions.csv` and `monthly_budgets.csv`, accepts rows with warnings, and rejects the import if either file has errors. Use `--input-dir` to select a different input directory and `--db-path` to select a different database.

The load initializes the schema and inserts the documented synthetic reference values. It converts CSV amounts to integer minor units using decimal arithmetic. Both fact files load in one transaction. Rerunning the same input updates rows by primary key and preserves counts. If the database contains keys absent from the files, reconciliation fails and rolls back the load. Use a fresh database to load a dataset that removes keys.

| Query under `sql/analysis/` | Output grain |
| --- | --- |
| `monthly_expense_summary.sql` | One row per calendar month with transactions |
| `department_spending.sql` | One row per department with transactions |
| `category_spending.sql` | One row per expense category with transactions |
| `budget_variance.sql` | One row per month, department, and category present in actuals or budgets |

The first three queries return counts and total actual spend. The variance query aggregates actuals before joining budgets. Budget-only groups have zero actuals. Unbudgeted groups have null budgets and null variances. Explicit zero budgets retain an amount variance. All returned monetary values are in minor units.
