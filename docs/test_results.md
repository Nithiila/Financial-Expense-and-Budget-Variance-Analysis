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
