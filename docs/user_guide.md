# Dashboard user guide

Generate and load the synthetic data using the [README](../README.md), then run `python -m streamlit run app/streamlit_app.py` from the repository root. The sidebar chooses the view and holds shared month, department, and category filters. The start month must be on or before the end month. Selecting no departments or categories gives an empty result.

| View | What it shows |
| --- | --- |
| Overview | Total expense, budget, variance, utilization, budget position, monthly trend, and department spending |
| Monthly trends | Actual spending by month, including zero-spend months in the selected range |
| Department analysis | Spending and variance ranks, charts, and detailed comparisons |
| Category analysis | The same analysis by expense category |
| Vendor analysis | Actual expense and transaction counts by vendor for the shared filters |
| Budget analysis | Department and category budget comparison tables |
| Transactions | Searchable transaction review, reasons for flags, and downloads |

Amounts use an unspecified reporting currency. Positive variance means spending above budget. A zero budget can have an amount variance, while its percentage metrics are unavailable. A missing budget is shown as unbudgeted. See [metric definitions](metric_definitions.md) for the formulas.

On Transactions, use the date, vendor, review status, search, and sort controls after choosing the shared filters. CSV and Excel transaction downloads contain the visible filtered rows and review reasons. The monthly report download covers the full chosen month, regardless of narrower transaction-review controls. Its workbook has an overview, department and category comparisons, monthly trend, and review candidates. A review flag asks for manual inspection; it is not a fraud conclusion.

If a chart or table is empty, expand the month range or restore department and category selections. If budget is unavailable, check whether the selected group has a matching monthly budget. For a repeatable demonstration, generate the default seeded data and choose June 2026; the [reconciliation report](../reports/validation/reconciliation_results.md) records its expected figures.
