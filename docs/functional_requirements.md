# Functional requirements

| Capability | Expected behavior | Implemented in |
| --- | --- | --- |
| Data generation | Recreate transactions and budgets with a fixed seed and configurable generation options | `scripts/generate_synthetic_data.py` |
| Validation | Check schema, references, dates, amounts, and duplicate keys; report errors and warnings | `src/data_validation/` |
| Database load | Load validated rows without duplicating keys and verify row counts | `src/database/` |
| Analytics | Calculate expense KPIs, variance, trends, vendor totals, and review flags | `src/analytics/` |
| Monthly report | Export overview, department, category, trend, and review worksheets | `src/reporting/excel_report.py` |
| Figures | Save five labeled spending and variance charts | `src/visualization/` |
| Dashboard | Apply shared month, department, and category filters to seven views | `app/streamlit_app.py` |
| Transaction export | Download visible review rows as CSV or Excel and a full-month workbook | `app/components/data_tables.py` |
| Batch command | Run generation through figures in one command and stop on a failed stage | `scripts/run_full_pipeline.py` |

The [test plan](test_plan.md) and [reconciliation results](../reports/validation/reconciliation_results.md) document representative checks.
