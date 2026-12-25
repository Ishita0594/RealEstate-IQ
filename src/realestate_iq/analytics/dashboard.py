"""Pandas equivalents of the Phase 4 reports. No database or environment file needed."""

from pathlib import Path

import pandas as pd

EXPORTS = Path(__file__).resolve().parents[3] / "data" / "exports"
FILES = ("properties", "users", "activity_events", "leads", "payments")
ALL = "All"


def read_tables(folder=EXPORTS):
    """Attach one dimension per ID. Never join payments or leads to raw events."""
    p, u, e, leads, pay = [pd.read_csv(folder / f"{name}.csv") for name in FILES]
    return prepare_tables(p, u, e, leads, pay)


def prepare_tables(p, u, e, leads, pay):
    """Apply identical price, date and revenue rules to either input."""
    p["bhk_group"] = p.bhk.astype("Int64").astype("string").fillna("Unknown")
    p["per_sqft"] = p.asking_price_inr / p.area_sqft.where(p.area_sqft > 0)
    device = u.set_index("user_id").device_type
    for frame, field in [(e, "event_timestamp"), (leads, "lead_timestamp")]:
        local = pd.to_datetime(frame[field], utc=True).dt.tz_convert("Asia/Kolkata")
        frame["month"] = local.dt.strftime("%Y-%m")
        frame["day"] = local.dt.normalize()
        frame["device"] = frame.user_id.map(device)
    leads["city"] = leads.property_id.map(p.set_index("property_id").city)
    pay["month"] = pay.payment_date.str[:7]
    pay["success"] = pay.payment_status.eq("success")
    pay["receipts"] = pay.amount_inr.where(pay.success, 0)
    return p, u, e, leads, pay


def select(frame, column, value):
    """All removes a restriction. Clearing a choice explicitly selects no rows."""
    if value == ALL:
        return frame
    if value is None:
        return frame.iloc[:0]
    return frame.loc[frame[column].eq(value)]


def pct(numerator, denominator):
    return 100 * numerator / denominator if denominator else None


def market_summary(ads):
    return (len(ads), ads.city.nunique(), ads.asking_price_inr.median(), ads.per_sqft.mean())


def demand_by_city(properties, users, events):
    """Q05 compares distinct active people to the entire city sample."""
    active = users.loc[users.user_id.isin(events.user_id)]
    supply = properties.groupby("city").size()
    seekers = active.groupby("preferred_city").size().reindex(supply.index, fill_value=0)
    return pd.DataFrame({"seekers": seekers, "listings": supply, "ratio": seekers / supply})


def funnel(events):
    """One count per session at each validated stage. Saving is optional."""
    steps = events.groupby("event_type").session_id.nunique()
    return steps.reindex(["search", "property_view", "contact_seller"], fill_value=0).rename(
        index={"search": "Search", "property_view": "Property view", "contact_seller": "Contact seller"}
    )


def returning_rate(events):
    """Q12 uses distinct local dates over the full reporting window."""
    days = events.groupby("user_id").day.nunique()
    return pct(days.ge(2).sum(), len(days))


def device_conversion(events, leads):
    visitors = events.groupby("device").user_id.nunique()
    people = leads.groupby("device").user_id.nunique().reindex(visitors.index, fill_value=0)
    return pd.DataFrame({"visitors": visitors, "enquirers": people, "rate": 100 * people / visitors})


def journey(events, leads):
    """Keep people, submissions and sessions separate even when users return."""
    stages = funnel(events)
    searches, views, contacts = stages
    visitors = events.user_id.nunique()
    return {
        "Active users": visitors, "Enquiries": len(leads),
        "User conversion": pct(leads.user_id.nunique(), visitors),
        "Search to view": pct(views, searches), "View to contact": pct(contacts, views),
        "Session conversion": pct(contacts, searches),
    }


def april_may(events, leads):
    """Fixed reference case. Recompute from unfiltered activity and submissions."""
    rows = {}
    for device in [ALL, "mobile", "desktop"]:
        for month in ["2025-04", "2025-05"]:
            actions = select(select(events, "device", device), "month", month)
            enquiries = select(select(leads, "device", device), "month", month)
            rows[device, month] = journey(actions, enquiries)
    return pd.DataFrame.from_dict(rows, orient="index")


def payment_summary(pay):
    success = int(pay.success.sum())
    return pay.receipts.sum(), success, pct(success, len(pay)), len(pay)


def revenue_months(pay):
    """Calculate growth before narrowing the month, but after filtering the plan."""
    revenue = pay.groupby("month").receipts.sum().sort_index()
    if revenue.empty:
        return pd.DataFrame(columns=["revenue", "growth"])
    months = pd.period_range(revenue.index.min(), revenue.index.max(), freq="M").astype(str)
    revenue = revenue.reindex(months)
    prior = revenue.shift()
    return pd.DataFrame({"revenue": revenue, "growth": 100 * (revenue - prior) / prior.where(prior > 0)})
