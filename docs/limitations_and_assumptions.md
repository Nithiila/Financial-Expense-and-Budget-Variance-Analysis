# Assumptions and limitations

- Every transaction, budget, vendor, and organizational label is synthetic. Figures are demonstration outputs, not financial statements.
- Amounts are stored as integer minor units; displayed values divide by 100. The project uses an unspecified reporting currency and does not perform exchange-rate conversion.
- Budgets have monthly department-category grain. A transaction can be unbudgeted if its month and dimensions have no matching budget row.
- Variance is budgeted actual minus budget. Positive values indicate overspending. A recorded zero budget can have a positive variance, but variance percentage and utilization are undefined because the denominator is zero.
- Month-over-month percentages are undefined when the previous month has zero spending. Missing months are represented with zero actual spending in trend ranges.
- Review flags are configurable indicators for manual inspection. They are not fraud findings.
- CSV validation checks the defined schema and reference values; it does not prove that synthetic records represent real business activity.
- The local SQLite database is intended for a single-user demonstration. There is no authentication, role control, or live source integration.
- Tests cover calculation and export behavior, including cross-output reconciliation. They do not verify a deployed browser session or external data feeds.
