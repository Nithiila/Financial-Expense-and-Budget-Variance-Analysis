# Financial Expense and Budget Variance Analysis

How much did each team spend, where did it go, and how does it compare with the budget? This project answers those questions with a reproducible finance workflow. It creates fictional expense data, checks it, loads it into SQLite, and turns it into a dashboard, an Excel report, and charts.

Everything in the dataset is synthetic. Amounts are shown in an unspecified reporting currency; this is a demonstration, not a financial statement.

## Get it running

Use Python 3.12 and run these commands from the repository root:

```sh
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements-lock.txt
python -m scripts.run_full_pipeline
python -m streamlit run app/streamlit_app.py
```

The pipeline generates the CSV files, validates them, loads SQLite, and creates a June 2026 Excel workbook and five charts. The last command opens the dashboard. Run `python -m scripts.run_full_pipeline --help` if you want a different report month or output paths.

`requirements-lock.txt` contains the full package set tested with Python 3.12 on Windows. `requirements.txt` lists the direct dependencies if you prefer to let pip resolve their indirect dependencies. Generated data, the database, figures, and Excel files are local outputs ignored by Git, so a fresh checkout needs to run the pipeline before opening the dashboard.

## What you can explore

- **Overview:** Total spending, budget, variance, utilization, and a quick view of monthly and department spending.
- **Monthly trends:** Spending over time, including months with no transactions.
- **Department and category analysis:** Spending ranks and budget comparisons that show where the largest differences are.
- **Vendor analysis:** Expense totals and transaction counts by vendor.
- **Budget analysis:** Department and category comparison tables.
- **Transactions:** Search and filter records, see why a transaction was flagged for review, and download the visible rows as CSV or Excel. You can also download a full-month Excel report.

The shared sidebar filters set the month range, departments, and categories for every view. Review flags are prompts to inspect a record; they do not imply fraud. The [dashboard user guide](docs/user_guide.md) explains the pages, filters, and exports in more detail.

## Run each step separately

The one-command pipeline is convenient for a first run. You can also run its stages individually:

```sh
python -m scripts.generate_synthetic_data
python -m scripts.validate_datasets
python -m scripts.load_database
python -m scripts.generate_monthly_report 2026-06-01
python -m scripts.generate_report_figures
```

The default generator uses seed 42 and creates 2,400 transactions across 12 months starting in January 2026, plus monthly department-category budgets. It adds a small number of unusually large expenses so the review workflow has something to find. Rerunning it with the same options recreates the same CSV data in `data/raw/`. Run the generator with `--help` to change the seed, date range, volume, unusual amount rate, or output folder.

Validation writes [data_quality_summary.md](reports/validation/data_quality_summary.md). Errors stop the load; warnings call out records worth reviewing. The loader creates the SQLite schema when needed, imports the valid rows, and checks row counts. You can also initialize the database directly with `python -m scripts.initialize_database`. Set `FINANCE_DB_PATH` or use `--db-path` on the relevant scripts to choose another database location.

The monthly workbook is saved under `reports/exports/excel/`. It has an overview, department and category budget comparisons, a monthly trend, and review candidates. The five static charts are saved under `reports/figures/`. See the [pipeline guide](docs/pipeline_workflow.md) for the full command list and [troubleshooting](docs/troubleshooting.md) if a step fails.

## Check the results

Run `python -m pytest -q` to test the validation rules, expense KPIs, variance and trend calculations, loading, dashboard services, and exports. The [test results](docs/test_results.md) and [reconciliation report](reports/validation/reconciliation_results.md) record the default synthetic run, including comparisons between CSV, SQLite, dashboard metrics, and Excel.

## How it is built

| Tool | Role |
| --- | --- |
| Python, pandas, NumPy | Generate data and prepare it for analysis |
| SQLite and SQL | Store validated records and query spending |
| Streamlit | Present the interactive dashboard |
| Matplotlib | Save report charts |
| openpyxl | Build formatted Excel reports |
| pytest | Check calculations and workflows |

For the details behind the numbers, see the [architecture](docs/architecture.md), [data model](docs/data_model.md), [metric definitions](docs/metric_definitions.md), and [assumptions](docs/limitations_and_assumptions.md). The [project requirements](docs/requirements.md) explain the synthetic-data boundary.

## Four-week build roadmap

| Week | Focus |
| --- | --- |
| 1 | Define the data model and validation rules; generate repeatable data and create the SQLite schema. |
| 2 | Load the data, calculate spending and budget metrics, and reconcile totals. |
| 3 | Build the dashboard, shared filters, charts, and transaction review. |
| 4 | Add Excel and CSV exports, test the full workflow, and document how to run it. |
