"""Interactive transaction review table and downloads."""

from datetime import date

import pandas as pd
import streamlit as st

from app.services.report_service import (
    SORT_FIELDS, monthly_report_bytes, review_transactions,
    transaction_csv_bytes, transaction_excel_bytes,
)


def render_transaction_review(all_transactions, selected_transactions, filters):
    st.header("Transaction review")
    st.caption(
        "Amounts use the reporting currency. Flags identify records for manual review "
        "and are not fraud conclusions. Click a column header to sort the table."
    )
    if not selected_transactions:
        st.info("No transactions match the shared month, department, and category filters.")
        return

    start = date.fromisoformat(min(row["transaction_date"] for row in selected_transactions))
    end = date.fromisoformat(max(row["transaction_date"] for row in selected_transactions))
    date_columns = st.columns(2)
    start_date = date_columns[0].date_input("From date", value=start, min_value=start, max_value=end)
    end_date = date_columns[1].date_input("Through date", value=end, min_value=start, max_value=end)
    if start_date > end_date:
        st.warning("From date must be on or before through date.")
        return

    vendors = sorted({row["vendor_id"] for row in selected_transactions})
    vendor_column, status_column = st.columns(2)
    selected_vendors = vendor_column.multiselect("Vendors", vendors, default=vendors)
    review_status = status_column.selectbox("Review status", ("All", "Flagged", "Unflagged"))
    search = st.text_input("Search ID, description, department, category, or vendor")
    order_column, direction_column = st.columns(2)
    sort_by = order_column.selectbox("Sort by", tuple(SORT_FIELDS))
    descending = direction_column.checkbox("Descending")

    rows = review_transactions(
        all_transactions, selected_transactions,
        start_date=start_date.isoformat(), end_date=end_date.isoformat(),
        vendors=selected_vendors, review_status=review_status, search=search,
        sort_by=sort_by, descending=descending,
    )
    if not rows:
        st.info("No transactions match these review filters.")
        return

    flagged_count = sum(row["review_status"] == "Flagged" for row in rows)
    st.caption(f"{len(rows):,} transactions · {flagged_count:,} flagged for review")
    frame = pd.DataFrame([
        {
            "ID": row["transaction_id"],
            "Date": row["transaction_date"],
            "Department": row["department_id"],
            "Category": row["category_id"],
            "Vendor": row["vendor_id"],
            "Description": row["description"],
            "Amount": row["amount_minor"] / 100,
            "Payment method": row["payment_method"],
            "Review status": row["review_status"],
            "Review reasons": row["review_reasons"],
        }
        for row in rows
    ])
    st.dataframe(
        frame, width="stretch", hide_index=True,
        column_config={"Amount": st.column_config.NumberColumn(format="%.2f")},
    )

    csv_column, excel_column = st.columns(2)
    csv_column.download_button(
        "Download filtered CSV", data=transaction_csv_bytes(rows),
        file_name="transaction_review.csv", mime="text/csv",
    )
    excel_column.download_button(
        "Download filtered Excel", data=transaction_excel_bytes(rows),
        file_name="transaction_review.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )

    st.subheader("Monthly report")
    st.caption(
        "The monthly Excel report includes the full selected month and its budget analysis. "
        "The review search, vendor, date, and status controls above apply to the transaction downloads."
    )
    months = sorted({
        row["transaction_date"][:7] + "-01"
        for row in selected_transactions
        if filters.start_month <= row["transaction_date"][:7] + "-01" <= filters.end_month
    })
    report_month = st.selectbox("Report month", months, index=len(months) - 1)
    st.download_button(
        "Download monthly Excel report", data=monthly_report_bytes(report_month),
        file_name=f"expense_report_{report_month[:7]}.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
