# Project overview

This project demonstrates a local expense and budget review using fictional records. It generates repeatable transactions and monthly department-category budgets, checks incoming data, loads accepted rows into SQLite, and presents spending, variance, trends, vendors, and review candidates in a dashboard and reports.

The [README](../README.md) contains the quick start. `python -m scripts.run_full_pipeline` runs generation, validation, loading, the monthly Excel report, and charts in sequence. `python -m streamlit run app/streamlit_app.py` opens the interactive dashboard after loading.

The data is synthetic only. The [architecture](architecture.md) describes the components; the [data model](data_model.md) and [metric definitions](metric_definitions.md) define the stored fields and calculations. The [final project summary](final_project_summary.md) records the verified run and its limitations.
