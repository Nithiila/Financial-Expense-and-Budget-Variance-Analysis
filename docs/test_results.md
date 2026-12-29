# Test results

The complete suite passed: **28 tests and 8 subtests** (`python -m pytest -q`). The end-to-end reconciliation test was added during this pass and passed after correcting its zero-budget expectation. A recorded zero budget is a budgeted group: its spending contributes to variance, while percentage metrics remain undefined for that group.

| Case | Result |
| --- | --- |
| Validation errors and duplicate keys | Passed |
| Empty KPI data and empty dashboard selection | Passed |
| Zero budget and missing budget behavior | Passed |
| Missing month and cumulative trend | Passed |
| Large and duplicate-like review candidates | Passed |
| CSV to SQLite repeat load and totals | Passed |
| Dashboard to Excel monthly reconciliation | Passed |
| Workbook layout and export formatting | Passed |
| Full pipeline stage order and failure stop | Passed |
| Vendor totals and shared dashboard filters | Passed |

Known limits: the suite uses synthetic fixtures and generated data only. It does not test live financial sources, user authentication, or a deployed Streamlit browser session. Review flags identify records for human review; they do not establish fraud. The dashboard check calls the same service used by the UI, so it verifies calculated values but not visual rendering.

## Browser acceptance check

A local Streamlit server was opened in headless Chrome. The Transactions view rendered, and its three download buttons produced nonempty files: `transaction_review.csv` (224,364 bytes), `transaction_review.xlsx` (123,105 bytes), and `expense_report_2026-12.xlsx` (10,786 bytes). These browser clicks supplement the automated export-content tests. Browser styling was not manually reviewed.

## Dependency reproducibility check

The pinned direct requirements were installed into a clean local package directory with Python 3.12. The resulting direct and indirect versions were recorded in `requirements-lock.txt`. Using that clean install, all 28 tests and 8 subtests passed and the one-command pipeline generated the CSVs, SQLite database, June workbook, and five figures. Plotly was removed because the application does not import it.
