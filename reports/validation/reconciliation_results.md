# Reconciliation results

All amounts below use exact integer minor units for comparison. The generated `data/raw/transactions.csv`, local SQLite database, saved June workbook, and dashboard service were checked together.

| Measure | CSV or SQLite | Dashboard or Excel | Result |
| --- | ---: | ---: | --- |
| All transaction rows | 2,400 CSV | 2,400 SQLite | Match |
| All transaction amount | $879,659.72 CSV | $879,659.72 SQLite | Match |
| Budget rows | 191 SQLite | — | Recorded |
| All budget amount | $767,185.83 SQLite | — | Recorded |
| June actual spend | $88,502.54 SQLite report data | $88,502.54 dashboard and Excel | Match |
| June transaction count | 211 SQLite report data | 211 Excel | Match |
| June budget | $61,564.57 SQLite report data | $61,564.57 dashboard and Excel | Match |
| June variance | $26,937.97 SQLite report data | $26,937.97 dashboard and Excel | Match |
| June utilization | 143.7556% SQLite report data | 143.7556% dashboard and Excel | Match |

The June dashboard check selected all departments and categories for June 2026. Excel values came from `reports/exports/excel/expense_report_2026-06.xlsx`. The integration fixture independently verifies repeatable loading, a missing February, a zero-budget category, an empty April filter result, and cross-output values.

Scope limit: these results describe the local synthetic dataset and its current generated artifacts. Re-run reconciliation after regenerating data or changing the database or workbook.

## Final end-to-end run

The default generator was rerun, followed by validation, SQLite loading, the June 2026 workbook, and all five report figures. Validation accepted all 2,400 transactions and 191 budgets, with no errors and 19 transaction warnings. The CSV and SQLite transaction totals both equal 87,965,972 minor units. The June dashboard and workbook both show actual spend of $88,502.54, budget of $61,564.57, and variance of $26,937.97. The June review returned 211 transactions; both filtered CSV and Excel downloads contained 211 rows. The in-memory monthly workbook matched the saved workbook's actual spend.
