"""Recalculate all 15 SQL results from Phase 3 CSVs, independently of PostgreSQL."""

import pandas as pd

from ..simulation.validate import read_exports, validate
from .run_queries import OUTPUT


def check(number, expected, keys):
    """Compare all columns and rows, allowing only the SQL display precision."""
    path, = OUTPUT.glob(f"{number:02}_*.csv")
    report = pd.read_csv(path)
    expected = expected.sort_values(keys).reset_index(drop=True)
    report = report.sort_values(keys).reset_index(drop=True)
    precision = 0.000501 if number == 5 else 0.005001
    pd.testing.assert_frame_equal(report, expected, check_dtype=False, check_exact=False,
                                  rtol=0, atol=precision)
    print(f"Q{number:02} passed: {len(report)} rows")


def growth(series, previous_name):
    """Month-to-month comparisons for the six complete, consecutive months."""
    previous = series.shift()
    result = series.to_frame()
    result[previous_name] = previous
    result["growth_pct"] = 100 * (series - previous) / previous.replace(0, float("nan"))
    return result.reset_index()


def main():
    tables = read_exports()
    validate(tables)
    p, u = tables["properties"], tables["users"]
    events, leads, pay = tables["activity_events"], tables["leads"], tables["payments"]
    ads = p.groupby("city").size().rename("listings")
    check(1, ads.reset_index(), "city")
    prices = p.groupby("city").asking_price_inr
    check(2, prices.agg(listings="size", median_ask_inr="median").reset_index(), "city")
    valid = p[p.area_sqft > 0]
    unit = (valid.asking_price_inr / valid.area_sqft).groupby(valid.city)
    check(3, unit.agg(priced_listings="size", avg_inr_per_sqft="mean").reset_index(), "city")
    groups = p.bhk.astype("string").fillna("Unknown").rename("bhk_group")
    by_bhk = p.groupby(groups).asking_price_inr.agg(listings="size", median_ask_inr="median")
    check(4, by_bhk.reset_index(), "bhk_group")

    # Start with unique accounts instead of counting the event rows.
    active = u[u.user_id.isin(events.user_id)]
    seekers = active.groupby("preferred_city").size().rename("active_seekers")
    cities = pd.concat([seekers, ads], axis=1).rename_axis("city")
    cities["seekers_per_listing"] = seekers / ads
    check(5, cities.reset_index(), "city")
    events["month_start"] = events.event_timestamp.dt.strftime("%Y-%m-01")
    mau = events.groupby("month_start").user_id.nunique().rename("active_users")
    months = pd.date_range("2025-01-01", periods=6, freq="MS").strftime("%Y-%m-%d").tolist()
    assert list(mau.index) == months
    check(6, mau.reset_index(), "month_start")
    check(7, growth(mau, "previous_users"), "month_start")

    # Validated sessions have one opening search. Use leads to cross-check contacts.
    searches = events.session_id.nunique()
    views = events.loc[events.event_type == "property_view", "session_id"].nunique()
    contacts = len(leads)
    check(8, pd.DataFrame([dict(searches=searches, views=views, contacts=contacts,
                                search_to_view_pct=100 * views / searches,
                                view_to_contact_pct=100 * contacts / views,
                                search_to_contact_pct=100 * contacts / searches)]), "searches")
    converted = active.user_id.isin(leads.user_id)
    devices = converted.groupby(active.device_type).agg(active_users="size", enquirers="sum")
    devices["conversion_pct"] = 100 * devices.enquirers / devices.active_users
    check(9, devices.reset_index(), "device_type")
    counts = leads.groupby("property_id").size()
    props = p[["city", "property_id"]].copy()
    props["enquiries"] = props.property_id.map(counts).fillna(0)
    check(10, props.groupby("city").enquiries.sum().reset_index(), "city")
    ranked = props[props.enquiries > 0].copy()
    ranked["city_rank"] = ranked.groupby("city").enquiries.rank(method="dense", ascending=False)
    check(11, ranked[ranked.city_rank <= 3], ["city", "property_id"])
    days = events.event_timestamp.dt.date.groupby(events.user_id).nunique()
    check(12, pd.DataFrame([dict(active_users=len(days), returning_users=days.gt(1).sum(),
                                 returning_pct=100 * days.gt(1).mean())]), "active_users")

    pay["month_start"] = pay.payment_date.str[:7] + "-01"
    pay["success"] = pay.payment_status.eq("success")
    pay["receipts"] = pay.amount_inr.where(pay.success, 0)
    revenue = pay.groupby("month_start").receipts.sum().rename("revenue_inr")
    assert list(revenue.index) == months
    check(13, growth(revenue, "previous_inr"), "month_start")
    plans = pay.groupby("plan_type").success.agg(attempts="size", successes="sum")
    plans["success_pct"] = 100 * plans.successes / plans.attempts
    plans["revenue_inr"] = pay.groupby("plan_type").receipts.sum()
    check(14, plans.reset_index(), "plan_type")

    rows = []
    for month in months[3:5]:
        for device in ["all", "mobile", "desktop"]:
            ids = u.user_id if device == "all" else u.loc[u.device_type == device, "user_id"]
            actions = events[(events.month_start == month) & events.user_id.isin(ids)]
            enquiries = leads[(leads.lead_timestamp.dt.strftime("%Y-%m-01") == month)
                              & leads.user_id.isin(ids)]
            visitors, people = actions.user_id.nunique(), enquiries.user_id.nunique()
            searches = actions.session_id.nunique()
            views = actions.loc[actions.event_type == "property_view", "session_id"].nunique()
            contacts = len(enquiries)
            rows.append(dict(month_start=month, device_type=device, events=len(actions),
                             active_users=visitors, enquirers=people, searches=searches,
                             views=views, contacts=contacts, user_conversion_pct=100 * people / visitors,
                             search_to_view_pct=100 * views / searches,
                             view_to_contact_pct=100 * contacts / views,
                             session_conversion_pct=100 * contacts / searches))
    check(15, pd.DataFrame(rows), ["month_start", "device_type"])


if __name__ == "__main__":
    main()
