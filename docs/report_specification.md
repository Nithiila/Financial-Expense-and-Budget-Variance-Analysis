# Monthly Excel report

Run `python -m scripts.generate_monthly_report YYYY-MM-01` against an initialized and loaded SQLite database. The report uses the selected calendar month for its expense summary, budget comparisons, and review candidates. The trend sheet covers all available months through the selected month and shows the selected month's change against the immediately preceding month when that month is within coverage.

| Worksheet | Content |
| --- | --- |
| Overview | Actual spend, transaction count, average and median amount, budgeted and unbudgeted actuals, budget, variance, utilization, month change, and review count |
| Departments | Actual and budget totals, variance amount and percentage, utilization, and status by department |
| Categories | The same budget comparison by expense category |
| Monthly trend | Calendar month, actual spend, month change, percentage change, and cumulative spend |
| Review candidates | Flagged synthetic transactions and their review reasons |

Amounts are displayed in the dataset's single reporting currency with two decimal places. Positive variance means over budget. Percentage cells are blank when the comparison has a zero or missing denominator. A missing budget is labeled unbudgeted. Flagged rows are review indicators, not fraud conclusions.
