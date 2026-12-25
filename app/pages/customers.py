"""Customer engagement and session conversion, with a fixed comparison."""

import streamlit as st

from app.components import charts as ch
from app.components import ui
from app.components.cases import comparison
from src.realestate_iq.analytics.dashboard import (
    device_conversion, funnel, journey, returning_rate, select,
)

_, _, events, leads, _ = ui.data()
month, device = ui.filters("customers", {
    "Month": (sorted(events.month.unique()), "All months"),
    "Device": (sorted(events.device.unique()), "All devices"),
}, "Returning users always cover six months for the selected device. The April–May case is fixed.")
ui.heading("Customer & Product Analytics", ui.period(month))
ui.check_selection([month, device])
history = select(events, "device", device)
actions = select(history, "month", month)
enquiries = select(select(leads, "device", device), "month", month)
if actions.empty:
    st.info("No activity matches these filters. Select another month or device.")
    st.stop()
metrics = journey(actions, enquiries)
stages = funnel(actions)
ui.cards([
    ("Active users", f"{metrics['Active users']:,}", "Distinct seekers", "users"),
    ("Property enquiries", f"{len(enquiries):,}", "Seller contacts", "chat"),
    ("Returning users", ui.percentage(returning_rate(history)), "2+ active days · Jan–Jun", "return"),
    ("Session conversion", ui.percentage(metrics["Session conversion"]), "Contacts ÷ search sessions", "rate"),
])
monthly = actions.groupby("month").user_id.nunique()
monthly_leads = enquiries.groupby("month").size().reindex(monthly.index, fill_value=0)
left, right = st.columns(2)
with left:
    ch.draw("users", "Monthly active users", "Distinct seekers with at least one action",
            ch.monthly(monthly, "Users", color=ch.NAVY), height=210)
with right:
    ch.draw("enquiries", "Monthly enquiries", "Accepted seller contacts · submissions",
            ch.monthly(monthly_leads, "Enquiries"), height=210)

left, right = st.columns(2)
with left:
    share = {k: f"{100 * v / stages.iloc[0]:.2f}% of search sessions" for k, v in stages.items()}
    ch.draw("funnel", "Session funnel", "Distinct sessions · shortlisting is optional",
            ch.bars(stages, "Sessions", color=[ch.NAVY, ch.LIGHT, ch.TEAL], sort=False, extra=share),
            height=172)
    st.caption(f"Search → view  {ui.percentage(metrics['Search to view'])}    ·    "
               f"View → contact  {ui.percentage(metrics['View to contact'])}")
with right:
    devices = device_conversion(actions, enquiries)
    devices.index = devices.index.str.title()
    details = {name: f"{row.enquirers:,.0f} enquirers / {row.visitors:,.0f} users"
               for name, row in devices.iterrows()}
    ch.draw("devices", "User conversion by device", "Distinct enquirers ÷ active users",
            ch.bars(devices.rate, "User conversion", ui.percentage, ch.TEAL, extra=details), height=172)
    st.caption(f"Across selected devices  {ui.percentage(metrics['User conversion'])} of active users enquired.")
counts = enquiries.groupby("city").size().reindex(sorted(leads.city.unique()), fill_value=0)
ch.draw("city_enquiries", "Enquiries by property city", "Submissions attributed to each advertised property’s city",
        ch.bars(counts, "Enquiries"))
with st.container(key="panel_comparison"):
    comparison(events, leads)
