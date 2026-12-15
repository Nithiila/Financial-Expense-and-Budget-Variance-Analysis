"""Reusable sidebar controls for month and expense dimensions."""

import streamlit as st

from app.services.filter_service import DashboardFilters, available_filters


def render_sidebar(transactions, comparisons):
    months, departments, categories = available_filters(transactions, comparisons)
    st.sidebar.subheader("Filters")
    first = st.sidebar.selectbox("From month", months, index=0)
    last = st.sidebar.selectbox("Through month", months, index=len(months) - 1)
    selected_departments = st.sidebar.multiselect(
        "Departments", departments, default=departments
    )
    selected_categories = st.sidebar.multiselect(
        "Categories", categories, default=categories
    )
    if first > last:
        st.sidebar.error("From month must be before or equal to through month.")
        st.stop()
    return DashboardFilters(
        first, last, tuple(selected_departments), tuple(selected_categories)
    )
