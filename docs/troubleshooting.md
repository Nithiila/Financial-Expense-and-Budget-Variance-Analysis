# Troubleshooting

| Symptom | Action |
| --- | --- |
| `No module named ...` | Activate the intended Python environment and run `python -m pip install -r requirements.txt` from the repository root. |
| Dashboard cannot open SQLite | Generate data and run `python -m scripts.load_database`; check `FINANCE_DB_PATH` if set. |
| Dashboard has no records | Confirm `data/raw/transactions.csv` and `monthly_budgets.csv` exist, then validate and load them. |
| Validation stops the load | Read `reports/validation/data_quality_summary.md`; correct invalid columns, dates, keys, or amounts before loading. |
| Existing database row-count mismatch | Use the original inputs or create a new database path for a different generated dataset. |
| Report month is empty | Check the generated date range and pass the first day of a covered month, for example `2026-06-01`. |
| Metrics look different across views | Check that the dashboard filters and report month match. The monthly workbook covers the full selected month; transaction exports contain the visible filtered rows. |

Run `python -m pytest -q` after code changes. See [test results](test_results.md) for the current synthetic-data checks.
