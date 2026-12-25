"""Seller promotion payments and fixed scenario summaries."""

import streamlit as st

from app.components import charts as ch
from app.components import ui
from app.components.cases import case_notes
from src.realestate_iq.analytics.dashboard import ALL, payment_summary, revenue_months, select

properties, users, events, leads, payments = ui.data()
month, plan = ui.filters("revenue", {
    "Month": (sorted(payments.month.unique()), "All months"),
    "Premium plan": (sorted(payments.plan_type.unique()), "All plans"),
}, "Growth compares the previous calendar month for the same plan. Both case studies keep their original scope.")
ui.heading("Revenue & Business Insights", ui.period(month))
ui.check_selection([month, plan])
plan_data = select(payments, "plan_type", plan)
selected = select(plan_data, "month", month)
if selected.empty:
    st.info("No payment attempts match these filters. Select another month or plan.")
    st.stop()

revenue, successes, rate, attempts = payment_summary(selected)
ui.cards([
    ("Platform revenue", ui.rupees(revenue), f"₹{revenue:,.0f} collected", "money"),
    ("Successful payments", f"{successes:,}", "Seller promotions", "check"),
    ("Payment success rate", ui.percentage(rate), "Successful ÷ attempted", "rate"),
    ("Payment attempts", f"{attempts:,}", f"{attempts - successes:,} failed", "card"),
])
trend = revenue_months(plan_data)
if month != ALL:
    trend = trend.loc[[month]]
left, right = st.columns(2)
with left:
    ch.draw("revenue", "Monthly platform revenue", "Successful seller payments · L = lakh",
            ch.monthly(trend.revenue, "Revenue", money=True, color=ch.NAVY), height=215)
with right:
    ch.draw("growth", "Monthly revenue growth", "Change vs prior month · January has no baseline",
            ch.monthly(trend.growth, "Revenue growth", growth=True), height=215)

summary = selected.groupby("plan_type").agg(
    collected=("receipts", "sum"), total=("payment_id", "size"), paid=("success", "sum"))
summary.index = summary.index.str.title()
plan_rates = 100 * summary.paid / summary.total
details = {name: f"{row.paid:,} successful / {row.total:,} attempts" for name, row in summary.iterrows()}
left, right = st.columns(2)
with left:
    ch.draw("plans", "Revenue by premium plan", "INR · payments for listing visibility",
            ch.bars(summary.collected, "Revenue", ui.rupees, ch.NAVY,
                    extra={name: f"₹{amount:,.0f}" for name, amount in summary.collected.items()}), height=152)
with right:
    ch.draw("success", "Payment success by plan", "Share of all attempts that succeeded",
            ch.bars(plan_rates, "Success rate", ui.percentage, ch.TEAL, extra=details), height=152)

ui.note("<b>Business case studies</b> · These simulations use fixed time periods, independent of the payment filters.")
case_notes(properties, users, events, leads)
