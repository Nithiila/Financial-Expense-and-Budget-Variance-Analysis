# Data model

The model uses fictional transactions, monthly budgets, and reference values. See the [data dictionary](data_dictionary.md) for field constraints and the [metric definitions](metric_definitions.md) for aggregation rules.

| Entity | Grain | Key |
| --- | --- | --- |
| Transactions | One posted synthetic expense | `transaction_id` |
| Monthly budgets | One allocation per calendar month, department, and category | `(month, department_id, category_id)` |
| Departments | One synthetic organizational unit | `department_id` |
| Expense categories | One synthetic expense classification | `category_id` |
| Vendors | One fictional supplier | `vendor_id` |
| Payment methods | One controlled payment method | `payment_method` |

Transactions reference one department, category, vendor, and payment method. Budgets reference one department and category. Each reference value can appear in many transactions or, where applicable, many budget rows. Keep identifiers stable across datasets and reject unknown references and duplicate keys during validation.

Derive the transaction's month from its date. Aggregate actuals by month, department, and category before combining them with budgets. Preserve the union of transaction and budget groups so budget-only and unbudgeted spending remain visible. Vendor and payment method support spending analysis at transaction grain. Budget comparisons use the dimensions present in the budget.

Store and calculate monetary values in integer minor units to preserve exact totals. CSV inputs express amounts in major units with up to two decimal places. Use one reporting currency with two decimal places throughout a dataset.

## SQLite implementation

[schema.sql](../src/database/schema.sql) creates six strict tables. The four reference tables store stable codes and display names. Foreign keys require those codes to exist before dependent rows can be inserted.

- `transactions` stores one expense per `transaction_id`. `transaction_date` is ISO calendar date text, and `amount_minor` is a positive integer in minor units.
- `monthly_budgets` stores one allocation per `(month, department_id, category_id)`. `month` is ISO date text for the first day of the month, and `budget_amount_minor` is a nonnegative integer in minor units. A missing allocation has no row.
- The transactions table has a date index and two indexes for department or category combined with a date range. The budget primary key supports month filtering, and two additional indexes support department or category combined with month.

Initialize with `python -m scripts.initialize_database` from the repository root. The path resolves from `--db-path`, then `FINANCE_DB_PATH`, then `data/database/finance_analysis.db`. Use Python's built-in `sqlite3` with SQLite 3.37 or newer for strict table support. Initialization creates tables and indexes and can be rerun without deleting rows. Load the synthetic reference rows before loading transactions and budgets. Applications can open the initialized file with `src.database.connection.connect_database()`, which enables foreign key enforcement on each connection.
