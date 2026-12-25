"""Shared entry point for the synthetic demo and local CSV study."""

from pathlib import Path

import streamlit as st

from app.components.ui import sidebar

st.set_page_config(
    page_title="RealEstate IQ – Marketplace Business & Product Intelligence",
    page_icon=":material/apartment:", layout="wide", initial_sidebar_state="expanded",
)
pages = [
    st.Page("app/pages/market.py", title="Market overview", icon=":material/grid_view:", default=True),
    st.Page("app/pages/customers.py", title="Customer analytics", icon=":material/group:", url_path="customers"),
    st.Page("app/pages/revenue.py", title="Revenue & insights", icon=":material/monitoring:", url_path="revenue"),
]
current = st.navigation(pages, position="hidden")
st.html(Path(__file__).parent / "app/components/style.css")
sidebar(pages, current)
current.run()
