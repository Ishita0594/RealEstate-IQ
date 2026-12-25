"""Check the data contract before exporting or loading any table."""

import pandas as pd

from .generate import END, EXPORTS, PLAN_PRICES, START, ZONE

KEYS = {"properties": "property_id", "users": "user_id", "activity_events": "event_id",
        "leads": "lead_id", "payments": "payment_id"}
ACTIONS = {"search", "property_view", "shortlist", "contact_seller"}


def require(condition, message):
    """Stop with an understandable error even when Python optimizations are on."""
    if not condition:
        raise ValueError(message)


def read_exports():
    """Read the same five CSVs a dashboard or database will receive."""
    tables = {name: pd.read_csv(EXPORTS / f"{name}.csv") for name in KEYS}
    tables["properties"]["bhk"] = tables["properties"].bhk.astype("Int64")
    tables["activity_events"]["property_id"] = tables["activity_events"].property_id.astype("Int64")
    for name, column in [("activity_events", "event_timestamp"), ("leads", "lead_timestamp")]:
        tables[name][column] = pd.to_datetime(tables[name][column], utc=True).dt.tz_convert(ZONE)
    return tables


def check_journeys(events, users, properties):
    """Check event order, session ownership and which ads could be contacted."""
    require(events.event_type.isin(ACTIONS).all(), "Unknown event type")
    search = events.event_type.eq("search")
    require(search.equals(events.property_id.isna()), "Only searches have blank property IDs")
    require(events.user_id.isin(users.user_id).all(), "Unknown seeker")
    require(events.property_id[~search].isin(properties.property_id).all(), "Unknown property")
    times = events.event_timestamp
    require(times.ge(START).all() and times.lt(END).all(), "Event outside simulation")
    signed_up = pd.to_datetime(users.set_index("user_id").signup_date).dt.tz_localize(ZONE)
    require((times.dt.normalize() > events.user_id.map(signed_up)).all(), "Event before signup")
    require(times.is_monotonic_increasing and events.event_id.is_monotonic_increasing,
            "Events must be in chronological ID order")
    require(not events.duplicated(["user_id", "event_timestamp"]).any(), "Tied seeker actions")

    sessions = events.groupby("session_id")
    require(sessions.user_id.nunique().eq(1).all(), "Shared session")
    require(sessions.event_type.first().eq("search").all() and search.sum() == sessions.ngroups,
            "One opening search required")
    contacts = events.event_type.eq("contact_seller")
    require(sessions.event_type.last().eq("contact_seller").sum() == contacts.sum(),
            "Contact must end the session")
    # Count earlier views within each session and property. A different ad cannot qualify.
    views = events.event_type.eq("property_view")
    viewed = views.groupby([events.session_id, events.property_id]).cumsum()
    require(viewed[~search].ge(1).all(), "Action without matching view")
    ads = events.loc[~search].merge(users, on="user_id").merge(properties, on="property_id")
    require(ads.preferred_city.eq(ads.city).all(), "Wrong city")
    require(ads.asking_price_inr.between(.45 * ads.budget_inr, ads.budget_inr).all(),
            "Price outside seeker budget band")


def validate(tables):
    """Reject broken keys, contradictory journeys and invalid payment attempts."""
    for name, key in KEYS.items():
        frame = tables[name]
        require(frame[key].is_unique and frame[key].gt(0).all(), f"Invalid key in {name}")
        optional = {"properties": ["bhk"], "activity_events": ["property_id"]}
        require(not frame.drop(columns=optional.get(name, [])).isna().any().any(),
                f"Missing required value in {name}")

    properties, users, events, leads, payments = [tables[name] for name in KEYS]
    require(len(properties) == 7500 and properties.bhk.isna().sum() == 456, "Property drift")
    require(users.preferred_city.isin(properties.city).all(), "Unknown preferred city")
    require(users.device_type.isin(["mobile", "desktop"]).all(), "Invalid device")
    require(users.budget_inr.gt(0).all() and users.preferred_bhk.gt(0).all(), "Invalid preference")
    for dates in (users.signup_date, payments.payment_date):
        parsed = pd.to_datetime(dates).dt.tz_localize(ZONE)
        require(parsed.ge(START).all() and parsed.lt(END).all(), "Date outside simulation")
    check_journeys(events, users, properties)

    contacts = events.loc[events.event_type.eq("contact_seller")]
    expected = contacts[["user_id", "property_id", "event_timestamp"]]
    actual = leads[["user_id", "property_id", "lead_timestamp"]]
    require(sorted(expected.itertuples(index=False, name=None)) ==
            sorted(actual.itertuples(index=False, name=None)), "Lead and contact mismatch")
    require(leads.lead_status.isin(["qualified", "unqualified", "pending"]).all(),
            "Invalid lead status")
    require(payments.property_id.isin(properties.property_id).all(), "Orphan payment")
    require(payments.payment_status.isin(["success", "failed"]).all(), "Invalid payment status")
    require(payments.amount_inr.eq(payments.plan_type.map(PLAN_PRICES)).all(),
            "Amount must match an approved plan")
