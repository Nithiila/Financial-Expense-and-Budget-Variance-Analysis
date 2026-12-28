# Non-functional requirements

- **Reproducibility:** The default synthetic generator uses a fixed seed. Generated CSVs and reports can be recreated on a fresh checkout with the documented commands.
- **Data integrity:** Validation must block errors before loading. SQLite keys and constraints protect table grain; monetary calculations use integer minor units.
- **Consistency:** Dashboard and workbook metrics use shared analytics rules. CSV, SQLite, and report totals are reconciled for the default run.
- **Usability:** Views provide clear units, filter behavior, review reasons, and messages for missing or empty selections. Reports format amounts and percentages for reading.
- **Maintainability:** Generation, validation, storage, analytics, reporting, and UI code live in separate modules. Tests cover core calculations and cross-output behavior.
- **Scope and privacy:** Only fictional data is used. The local demonstration has no authentication, multi-user deployment, or external finance integrations.

See [limitations and assumptions](limitations_and_assumptions.md) for interpretation limits and [test results](test_results.md) for the verified checks.
