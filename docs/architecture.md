# Architecture

The project runs locally and uses generated data only. Python scripts form the batch workflow; Streamlit reads the resulting SQLite database for interactive analysis.

```text
Synthetic generator → data/raw/*.csv → validation → SQLite database
                                              ↓             ↓
                                        quality report   analytics services
                                                           ↓          ↓
                                                     Streamlit UI   Excel/charts
```

## Components

| Layer | Main location | Responsibility |
| --- | --- | --- |
| Generation | `src/data_generation/`, `scripts/generate_synthetic_data.py` | Repeatable transactions, budgets, and reference data |
| Validation | `src/data_validation/`, `scripts/validate_datasets.py` | Schema, date, key, amount, and reference checks |
| Storage | `src/database/`, `scripts/load_database.py` | Constrained SQLite tables and repeatable import |
| Calculations | `src/analytics/`, `sql/analysis/` | Expense KPIs, trends, variance, and review flags |
| Reports | `src/reporting/`, `src/visualization/` | Excel workbook and static figures |
| Dashboard | `app/streamlit_app.py`, `app/services/`, `app/components/` | Shared filters, views, review, and downloads |

## Database grain and keys

`transactions` holds one row per `transaction_id`, with a transaction date, department, category, vendor, description, amount in integer minor units, and payment method. `monthly_budgets` holds one row per first-of-month, department, and category. Reference tables constrain valid departments, categories, and vendors. The two fact tables connect analytically through month, department, and category; transactions may have no matching budget. Date and dimension indexes support common filters. See [data model](data_model.md) and [SQL documentation](sql_documentation.md) for the full schema.

The dashboard and report code use the same analytics modules and SQLite records. Calculations use integer minor units until display or export. This keeps totals consistent across CSV import, SQLite, the dashboard, and Excel. [Metric definitions](metric_definitions.md) describe the formulas and missing-budget behavior.
