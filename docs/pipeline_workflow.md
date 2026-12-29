# Local pipeline workflow

Run commands from the repository root after installing `requirements-lock.txt` with Python 3.12. The lock file records the tested direct and indirect dependency versions.

Run `python -m scripts.run_full_pipeline` to execute all batch steps below in order. It stops if validation or another stage fails. The default workbook month is June 2026; `--report-month YYYY-MM-01` and path options are available through `--help`. Start the dashboard separately after the batch run.

| Step | Command | Output |
| --- | --- | --- |
| Generate | `python -m scripts.generate_synthetic_data` | Synthetic CSVs in `data/raw/` |
| Validate | `python -m scripts.validate_datasets` | `reports/validation/data_quality_summary.md` |
| Initialize, if needed | `python -m scripts.initialize_database` | SQLite schema in `data/database/finance_analysis.db` |
| Load | `python -m scripts.load_database` | Validated SQLite records and row-count check |
| Charts | `python -m scripts.generate_report_figures` | PNG figures in `reports/figures/` |
| Monthly workbook | `python -m scripts.generate_monthly_report 2026-06-01` | Workbook in `reports/exports/excel/` |
| Dashboard | `python -m streamlit run app/streamlit_app.py` | Local interactive app |
| Tests | `python -m pytest -q` | Console test results |

The loader initializes the schema, so explicit initialization is optional for the usual workflow. Validation errors stop loading; warnings identify records for review. Loading the same valid files again updates matching keys without adding duplicate rows. Changing the input population may require a fresh database because the loader checks table row counts against source files. Set `FINANCE_DB_PATH` or use the scripts' `--db-path` option to use another database. Use each script's `--help` for supported path and generation options.

The default generated data starts in January 2026 and covers 12 months. Choose a reporting month in that range for a populated workbook. Generated artifacts are ignored by Git; regenerate them on a new checkout before opening the dashboard.
