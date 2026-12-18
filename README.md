# Financial Expense and Budget Variance Analysis

This project demonstrates how a finance team can compare monthly spending with approved budgets, identify the departments and expense categories driving variances, and review the transactions behind those differences. The synthetic dataset generator is available. The rest of the pipeline, dashboard, and reports are planned deliverables.

## Generate synthetic data

From the repository root, install the dependencies and run the generator:

```sh
python -m pip install -r requirements.txt
python -m scripts.generate_synthetic_data
```

The generator writes `transactions.csv` and `monthly_budgets.csv` to `data/raw/` and replaces those files on rerun. By default, seed 42 generates 2,400 transactions across 12 months starting January 2026, with 1% of amounts amplified for review. Use `--help` to see options for seed, date range, volume, unusual amount rate, and output directory.

## Validate synthetic data

Run `python -m scripts.validate_datasets` to write the [data quality summary](reports/validation/data_quality_summary.md). Use `--input-dir` for incoming CSVs and `--report` to choose a report path. The command exits with status 1 for errors. Warnings flag unusually high values for review and allow otherwise valid records through.

## Initialize SQLite

Run `python -m scripts.initialize_database` to create the schema at `data/database/finance_analysis.db`. Set `FINANCE_DB_PATH` or pass `--db-path` for a different location. Initialization creates the tables and indexes. See the [data model](docs/data_model.md#sqlite-implementation) for table grain, keys, and loading order.

Run `python -m scripts.load_database` to validate and load both synthetic CSVs, then reconcile the SQLite row counts. See the [SQL guide](docs/sql_documentation.md) for the analysis queries and how reruns work.

## Generate an Excel report

Run `python -m scripts.generate_monthly_report 2026-06-01` after loading the database. The workbook is saved to `reports/exports/excel/` and contains an overview, department and category budget comparisons, monthly trends through the chosen month, and transactions flagged for manual review. Pass `--db-path` or `--output` to override the default paths.

Run `python -m scripts.generate_report_figures` to save five Matplotlib charts under `reports/figures/`. Use `--db-path` for another initialized database and `--output-dir` for another figure directory.

## Launch the dashboard

After generating and loading synthetic records, run `streamlit run app/streamlit_app.py`. Use the sidebar to choose a view, month range, departments, and categories. The app reads the database path from `FINANCE_DB_PATH` or the project default.

The Transactions view adds date, vendor, review status, search, and sort controls. Its CSV and Excel downloads contain the visible filtered rows, including review reasons. It also offers the existing full-month Excel report for a selected month.

## Scope

- Generate and validate synthetic transactions, monthly budgets, departments, expense categories, and vendors.
- Load validated records into SQLite and calculate monthly spending, budget utilization, and variance by department and category.
- Explore spending trends, vendor totals, and flagged transactions in a Streamlit dashboard.
- Export reconciled summaries and transaction details to Excel and CSV.

All inputs and outputs use synthetic data. See [project requirements](docs/requirements.md) for the data boundary, calculation rules, and acceptance criteria.

## Technology stack

| Technology | Planned use |
| --- | --- |
| Python, pandas, NumPy | Generate data, validate inputs, and calculate metrics |
| SQLite and SQL | Store validated records and query analytical summaries |
| Streamlit and Plotly | Build the dashboard and interactive charts |
| openpyxl | Create formatted Excel reports |
| pytest | Verify metric calculations, pipeline behavior, and reporting |

## Four-week roadmap

| Week | Deliverable |
| --- | --- |
| 1 | Define schemas and validation rules. Generate repeatable synthetic datasets and create the SQLite schema. |
| 2 | Load validated data and build monthly, department, category, and vendor analyses. Reconcile spending and budgets to source totals. |
| 3 | Build the dashboard with filters, trend and variance charts, vendor summaries, and transaction review. |
| 4 | Produce Excel and CSV exports, verify dashboard and report totals against the database, and document how to run the workflow. |
