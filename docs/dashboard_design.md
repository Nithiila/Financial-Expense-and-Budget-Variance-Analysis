# Dashboard design

The active Streamlit entry point is `app/streamlit_app.py`. Navigation uses its sidebar **View** control; shared month, department, and category filters are applied by `app/services/filter_service.py`. The dashboard reads the initialized SQLite database through `app/services/data_service.py`.

| View | Main content |
| --- | --- |
| Overview | Expense, budget, variance, and utilization KPIs; budget position; monthly and department charts |
| Monthly trends | Spending trend and month-level table |
| Department analysis | Spend and variance ranks, charts, and budget comparison |
| Category analysis | The same analysis by category |
| Vendor analysis | Filtered vendor expense totals and transaction counts |
| Budget analysis | Department and category comparison tables |
| Transactions | Date, vendor, status, search, and sort controls; review reasons and downloads |

The shared filters apply before view-specific calculations. Empty selections show explanatory messages. Positive variance denotes spending above budget, and missing budgets are identified as unbudgeted. Review flags support manual inspection only. Transaction CSV and Excel downloads contain visible review rows; the monthly workbook covers a full chosen month. See the [user guide](user_guide.md) for use and [metric definitions](metric_definitions.md) for formulas.
