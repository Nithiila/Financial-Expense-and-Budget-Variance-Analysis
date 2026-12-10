# Financial metric definitions

Use validated records from the [data model](data_model.md). Calculate monetary metrics in the dataset's reporting currency. Display unavailable metrics as `N/A` and retain them as null in machine-readable outputs.

| Metric | Calculation |
| --- | --- |
| Actual spend | Sum of transaction amounts in the selected period and dimensions. A covered period or budgeted group with no transactions has zero actual spend. |
| Transaction count | Number of validated transaction rows. An empty selection has zero transactions. |
| Average transaction amount | Actual spend divided by transaction count. Unavailable for an empty selection. |
| Median transaction amount | Middle amount after sorting, or the average of the two middle amounts for an even count. Unavailable for an empty selection. |
| Variance amount | Actual spend minus budget for the same budgeted groups. Positive indicates overspending, negative indicates underspending, and zero indicates spending on budget. |
| Variance percentage | `(actual spend - budget) / budget × 100` for the same budgeted groups when their total budget is positive. |
| Budget utilization | `actual spend / budget × 100` for the same budgeted groups when their total budget is positive. Values above 100% indicate overspending. |
| Month-over-month change amount | Current month's actual spend minus the immediately preceding calendar month's actual spend, using the same dimension filters. |
| Month-over-month change percentage | `(current actual spend - prior actual spend) / prior actual spend × 100` when prior actual spend is positive. |
| Cumulative spending | Running sum of actual spend from the first month in the selected inclusive period through the current month. |

## Zero and missing values

- With an explicit zero budget, variance amount equals actual spend. Variance percentage and utilization are unavailable at that grain.
- Without a budget row, show the actual spend and mark the group unbudgeted. Budget, variance amount, variance percentage, and utilization are unavailable for that group.
- With a positive budget and no transactions, actual spend is zero, variance amount is the negative budget, variance percentage is −100%, and utilization is 0%.
- With zero prior-month spending, month-over-month amount is available and the percentage is unavailable. When the prior calendar month is outside dataset coverage, both changes are unavailable. A covered month without transactions has zero spend. A dashboard date filter may hide the prior month while the calculation still uses it.

## Calculation assumptions

- Use complete calendar months within the configured synthetic reporting window and assign actuals by transaction date. The initial model covers positive expenses. Refunds, credits, and currency conversion are outside this model.
- Aggregate actuals at the budget grain before joining. For variance rollups, sum budgets and the corresponding actuals across all budgeted groups, including zero allocations and budget-only groups. Show all actuals in the actual spend KPI and expose unbudgeted actuals separately. When no groups are budgeted, budget comparison metrics are unavailable.
- Calculate rollup percentages from summed amounts and round only for presentation. Month-over-month changes use total actual spend, including unbudgeted spending.
- Under vendor or payment method filters, display spending and spending trends. Budget comparison metrics are unavailable because allocations have neither dimension.

For example, two budgeted groups have actuals of 120 and 30 against budgets of 100 and 0. A third group has 20 in unbudgeted actuals. Total actual spend is 170. The budgeted groups contribute 150 in actuals and 100 in budget, giving a variance of 50, variance percentage of 50%, and utilization of 150%. If total prior-month actuals were 100, month-over-month change would be 70 in currency units and 70%.

## Expense analytics API

`src.analytics.expense_metrics` provides `expense_summary`, `expenses_by_department`, and `expenses_by_category`. Pass validated SQLite rows or mappings containing `amount_minor` and the requested grouping field. Totals use integer minor units. Average and median use Decimal minor units and can contain fractions. Grouped results contain the groups present in the input, ordered by code.

`src.analytics.monthly_trends.monthly_spending` also requires `transaction_date`. Pass both `start_month` and `end_month` to define inclusive dataset coverage, including months with no rows after dimension filtering. Omit both to infer coverage from the first and last transaction months. Empty input without bounds returns an empty series. Compute trends across coverage before applying display-only date filters so the first displayed month can retain its prior-month comparison.

`department_trends` and `category_trends` use the same coverage and return chart-ready rows sorted by group code and calendar month. Each series includes zero-spend months within coverage. Groups present only outside an explicitly selected range are omitted. Cumulative spending resets at the start of that range. The first month's change is unavailable because its preceding month is outside the selected range.

## Budget analytics API

Pass a SQLite connection to `src.analytics.budget_variance.budget_comparisons` to get one row per month, department, and category present in either actuals or budgets. Pass those rows to `rollup_budget_comparisons` with `month`, `department_id`, or `category_id` to summarize along that dimension.

Each row reports total, budgeted, and unbudgeted actuals in minor units. A positive variance is over budget, a negative variance is under budget, and zero is on budget. A group with no allocation has status `unbudgeted`. Percentages use Decimal percentage points and are unavailable when the budget is zero or absent. Rollups recompute percentages and status from the summed budget and its corresponding actuals.

## Transaction review indicators

`src.analytics.outlier_review.flag_transactions` accepts validated transaction rows with amounts in integer minor units and returns flagged copies with `review_flag` and `review_reasons`. `ReviewRules` controls the minimum amount, required peer count, category and department median multipliers, and duplicate date window. The defaults require at least five other transactions in a category or department, an amount of at least 10,000 minor units, and an amount greater than eight times the peer median. The candidate transaction is excluded from its reference median.

Duplicate-like records share department, category, vendor, payment method, exact amount, and a description compared after case and whitespace normalization. Records within two calendar days flag each other and name the matching transaction IDs. A row may carry multiple reasons. These indicators identify synthetic records for manual review and do not assert fraud or an actual duplicate payment.
