"""Streamlit entry point for synthetic expense and budget analysis."""

import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pandas as pd
import streamlit as st

from app.config import APP_TITLE, NAVIGATION
from app.components.data_tables import render_transaction_review
from app.components.sidebar_filters import render_sidebar
from app.services.analytics_service import dashboard_metrics, ranked_comparisons
from app.services.data_service import load_dashboard_data


def amount(value):
    return "N/A" if value is None else f"{value / 100:,.2f}"


def percent(value):
    return "N/A" if value is None else f"{value:.1f}%"


def comparison_table(rows, label):
    return pd.DataFrame([
        {
            label: row[label],
            "Actual": amount(row["actual_spend_minor"]),
            "Budget": amount(row["budget_amount_minor"]),
            "Variance": amount(row["variance_minor"]),
            "Status": row["status"],
        }
        for row in rows
    ])


def render_dimension_analysis(rows, dimension, title):
    st.header(title)
    st.caption(
        "Amounts in reporting currency. Variance equals budgeted actual minus budget. "
        "Utilization compares budgeted actual with budget."
    )
    if not rows:
        st.info("No spending or budget groups match these filters.")
        return

    ranked = ranked_comparisons(rows, dimension)
    over_budget = [row for row in ranked if row["status"] == "over budget"]
    if over_budget:
        names = ", ".join(
            f'{row[dimension]} ({amount(row["variance_minor"])})'
            for row in sorted(over_budget, key=lambda row: -row["variance_minor"])
        )
        st.warning(f"Over budget · {len(over_budget)} {title.lower()} group(s): {names}")
    else:
        st.info("No over-budget groups match these filters.")

    spend_chart, variance_chart = st.columns(2)
    with spend_chart:
        st.subheader("Spending rank")
        spend_frame = pd.DataFrame([
            {dimension: row[dimension], "Actual expense": row["actual_spend_minor"] / 100}
            for row in ranked
        ]).set_index(dimension)
        st.bar_chart(spend_frame, horizontal=True)
    with variance_chart:
        st.subheader("Variance rank")
        st.caption("Positive values indicate overspending. Unbudgeted groups have no variance.")
        budgeted = sorted(
            (row for row in ranked if row["variance_minor"] is not None),
            key=lambda row: -row["variance_minor"],
        )
        if budgeted:
            variance_frame = pd.DataFrame([
                {dimension: row[dimension], "Variance": row["variance_minor"] / 100}
                for row in budgeted
            ]).set_index(dimension)
            st.bar_chart(variance_frame, horizontal=True)
        else:
            st.info("No budget allocations match these filters.")

    st.subheader("Budget comparison")
    table = pd.DataFrame([
        {
            dimension.replace("_id", "").title(): row[dimension],
            "Spending rank": row["spending_rank"],
            "Variance rank": row["variance_rank"],
            "Actual expense": row["actual_spend_minor"] / 100,
            "Budgeted actual": row["budgeted_actual_minor"] / 100,
            "Unbudgeted actual": row["unbudgeted_actual_minor"] / 100,
            "Budget": row["budget_amount_minor"] / 100 if row["budget_amount_minor"] is not None else None,
            "Variance": row["variance_minor"] / 100 if row["variance_minor"] is not None else None,
            "Variance %": float(row["variance_pct"]) if row["variance_pct"] is not None else None,
            "Utilization %": float(row["utilization_pct"]) if row["utilization_pct"] is not None else None,
            "Status": row["status"],
        }
        for row in ranked
    ])
    highlighted = table.style.map(
        lambda status: "background-color: #FCE8E6; color: #7A2220"
        if status == "over budget" else "",
        subset=["Status"],
    )
    st.dataframe(
        highlighted,
        width="stretch",
        hide_index=True,
        column_config={
            column: st.column_config.NumberColumn(format="%.2f")
            for column in ("Actual expense", "Budgeted actual", "Unbudgeted actual", "Budget", "Variance")
        }
        | {
            column: st.column_config.NumberColumn(format="%.1f%%")
            for column in ("Variance %", "Utilization %")
        },
    )


def main():
    st.set_page_config(page_title=APP_TITLE, page_icon="📊", layout="wide")
    st.title(APP_TITLE)
    st.caption("Synthetic financial data")

    with st.spinner("Loading expense data"):
        try:
            transactions, comparisons = load_dashboard_data()
        except (OSError, sqlite3.Error) as error:
            st.error(f"Could not open the SQLite database. Run the data load pipeline first. ({error})")
            st.stop()
    if not transactions and not comparisons:
        st.info("The database has no expense or budget records. Generate and load the synthetic data first.")
        st.stop()

    section = st.sidebar.radio("View", NAVIGATION)
    filters = render_sidebar(transactions, comparisons)
    data = dashboard_metrics(transactions, comparisons, filters)

    if section == "Overview":
        st.header("Overview")
        st.caption("Amounts in reporting currency. Variance equals budgeted actual minus budget.")
        columns = st.columns(4)
        columns[0].metric("Total expense", amount(data["summary"]["actual_spend_minor"]))
        columns[1].metric("Budget", amount(data["budget_amount_minor"]))
        columns[2].metric("Budgeted variance", amount(data["variance_minor"]))
        columns[3].metric("Budget utilization", percent(data["utilization_pct"]))

        st.subheader("Budget position")
        st.caption("Group counts use one month, department, and category combination.")
        position = st.columns(4)
        position[0].metric("Over budget groups", data["over_budget_groups"])
        position[1].metric("Overspend", amount(data["over_budget_minor"]))
        position[2].metric("Under budget groups", data["under_budget_groups"])
        position[3].metric("Underspend", amount(data["under_budget_minor"]))

        if data["unbudgeted_actual_minor"]:
            st.info(f'Unbudgeted expense: {amount(data["unbudgeted_actual_minor"])} in reporting currency.')
        if not data["transactions"]:
            st.info("No transactions match these filters.")
        if data["budget_amount_minor"] is None:
            st.info("No budget allocations match these filters.")

        trend_column, department_column = st.columns(2)
        with trend_column:
            st.subheader("Monthly expense trend")
            st.caption("Actual expense in reporting currency, including zero-spend months.")
            trend_frame = pd.DataFrame([
                {"Month": row["month"][:7], "Actual expense": row["actual_spend_minor"] / 100}
                for row in data["trend"]
            ]).set_index("Month")
            st.line_chart(trend_frame)
        with department_column:
            st.subheader("Department spending")
            st.caption("Actual expense in reporting currency for the selected filters.")
            if data["department_spending"]:
                department_frame = pd.DataFrame([
                    {"Department": row["department_id"], "Actual expense": row["actual_spend_minor"] / 100}
                    for row in data["department_spending"]
                ]).set_index("Department").sort_values("Actual expense", ascending=False)
                st.bar_chart(department_frame, horizontal=True)
            else:
                st.info("No department spending matches these filters.")

    elif section == "Monthly trends":
        st.header("Monthly trends")
        chart = pd.DataFrame([
            {"Month": row["month"][:7], "Actual expense": row["actual_spend_minor"] / 100}
            for row in data["trend"]
        ]).set_index("Month")
        st.line_chart(chart)
        st.dataframe(chart, width="stretch")
        if not data["transactions"]:
            st.info("No transactions match these filters. Covered months show zero expense.")

    elif section == "Department analysis":
        render_dimension_analysis(data["departments"], "department_id", "Department analysis")

    elif section == "Category analysis":
        render_dimension_analysis(data["categories"], "category_id", "Category analysis")

    elif section == "Vendor analysis":
        st.header("Vendor analysis")
        st.caption("Actual expense by vendor for the selected months, departments, and categories. Amounts use the reporting currency.")
        if not data["vendor_spending"]:
            st.info("No vendor spending matches these filters.")
        else:
            vendors = sorted(data["vendor_spending"], key=lambda row: (-row["actual_spend_minor"], row["vendor_id"]))
            vendor_frame = pd.DataFrame([
                {
                    "Vendor": row["vendor_id"],
                    "Transactions": row["transaction_count"],
                    "Actual expense": row["actual_spend_minor"] / 100,
                }
                for row in vendors
            ])
            st.bar_chart(vendor_frame.set_index("Vendor")[["Actual expense"]], horizontal=True)
            st.dataframe(
                vendor_frame, width="stretch", hide_index=True,
                column_config={"Actual expense": st.column_config.NumberColumn(format="%.2f")},
            )

    elif section == "Budget analysis":
        st.header("Budget analysis")
        if not data["comparisons"]:
            st.info("No budget or spending groups match these filters.")
        else:
            st.subheader("Departments")
            st.dataframe(comparison_table(data["departments"], "department_id"), width="stretch")
            st.subheader("Categories")
            st.dataframe(comparison_table(data["categories"], "category_id"), width="stretch")

    else:
        render_transaction_review(transactions, data["transactions"], filters)


if __name__ == "__main__":
    main()
