"""Create six months of illustrative activity over the fixed Phase 2 sample."""

from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
PROPERTIES = ROOT / "data/processed/properties.csv"
PROPERTY_HASH = "264189b6c31406319fee6ca36b782ecd471294635bcd893451391c9e44914774"
EXPORTS = ROOT / "data/exports"
SEED = 42
ZONE = "Asia/Kolkata"
START = pd.Timestamp("2025-01-01", tz=ZONE)
END = pd.Timestamp("2025-07-01", tz=ZONE)  # exclusive
DAYS = (END - START).days
MONTHLY_SESSIONS = [1250, 1500, 1650, 1750, 2450, 1750]
PLAN_PRICES = {"featured": 999, "spotlight": 1999}


def make_users(properties, rng):
    """Give seekers a preferred city and a budget based on local asking prices."""
    size = 5000
    cities = ["Bangalore", "Chennai", "Hyderabad", "Kolkata", "Mumbai", "New Delhi", "Pune"]
    # Intentionally give Hyderabad and Mumbai more interest per sampled ad.
    city = rng.choice(cities, size, p=[.22, .09, .13, .08, .18, .13, .17])
    signup_day = rng.integers(0, DAYS - 1, size)
    signup_day[:400] = 0  # opening registrations make early traffic possible
    median = properties.groupby("city")["asking_price_inr"].median()
    typical_price = pd.Series(city).map(median).to_numpy()
    budgets = typical_price * rng.lognormal(0, .5, size)
    return pd.DataFrame({
        "user_id": np.arange(1, size + 1),
        "signup_date": (START + pd.to_timedelta(signup_day, unit="D")).strftime("%Y-%m-%d"),
        "preferred_city": city,
        "device_type": rng.choice(["mobile", "desktop"], size, p=[.7, .3]),
        "budget_inr": (budgets / 100000).round().clip(10, 500).astype(int) * 100000,
        "preferred_bhk": rng.choice([1, 2, 3, 4], size, p=[.19, .46, .28, .07]),
    })


def schedule_visits(users, rng):
    """Choose returning and new seekers, at most once per day after signup."""
    signup = pd.to_datetime(users.signup_date).dt.tz_localize(ZONE)
    # Some accounts never visit. More frequent visitors have larger weights.
    interest = rng.choice([0, 1, 3], len(users), p=[.08, .66, .26])
    visits = []
    for month, total in enumerate(MONTHLY_SESSIONS, 1):
        first = START.replace(month=month)
        days = np.arange(first.days_in_month)
        if month == 1:
            days = days[1:]
        dates, counts = np.unique(rng.choice(days, total), return_counts=True)
        for offset, count in zip(dates, counts):
            day = first + pd.Timedelta(days=int(offset))
            age = (day - signup).dt.days.to_numpy()
            weights = interest * np.where(age <= 0, 0, np.where(age <= 45, 3, 1))
            indices = rng.choice(len(users), count, replace=False, p=weights / weights.sum())
            for index in indices:
                start = day + pd.Timedelta(minutes=int(rng.integers(7 * 60, 23 * 60)))
                visits.append((start, index))
    return sorted(visits)


def make_events(users, properties, rng):
    """Build ordered sessions, allowing search exits and direct enquiries."""
    inventory = {}
    for city, group in properties.groupby("city"):
        inventory[city] = (group.property_id.to_numpy(), group.asking_price_inr.to_numpy(),
                           group.bhk.fillna(0).to_numpy())

    rows = []
    accounts = list(users.itertuples(index=False))
    for session_id, (time, index) in enumerate(schedule_visits(users, rng), 1):
        user = accounts[index]
        rows.append((user.user_id, None, session_id, "search", time))
        ids, prices, bedrooms = inventory[user.preferred_city]
        affordable = (prices <= user.budget_inr) & (prices >= .45 * user.budget_inr)
        choices = ids[affordable]
        if not len(choices) or rng.random() >= .79:
            continue

        # Prefer the requested BHK. Unknown BHK can still be viewed.
        matching = ids[affordable & (bedrooms == user.preferred_bhk)]
        if len(matching) and rng.random() < .75:
            choices = matching
        n_views = min(len(choices), rng.choice([1, 2, 3, 4], p=[.38, .35, .20, .07]))
        viewed = rng.choice(choices, n_views, replace=False)
        for property_id in viewed:
            time += pd.Timedelta(seconds=int(rng.integers(30, 181)))
            rows.append((user.user_id, property_id, session_id, "property_view", time))
            if rng.random() < .20:
                time += pd.Timedelta(seconds=int(rng.integers(10, 61)))
                rows.append((user.user_id, property_id, session_id, "shortlist", time))

        # May is a deliberately simulated conversion drop, strongest on mobile.
        contact_chance = .18
        if time.month == 5:
            contact_chance = .065 if user.device_type == "mobile" else .135
        if rng.random() < contact_chance:
            time += pd.Timedelta(seconds=int(rng.integers(30, 181)))
            rows.append((user.user_id, rng.choice(viewed), session_id, "contact_seller", time))

    events = pd.DataFrame(rows, columns=["user_id", "property_id", "session_id",
                                         "event_type", "event_timestamp"])
    events["property_id"] = events.property_id.astype("Int64")
    events = events.sort_values("event_timestamp", kind="stable").reset_index(drop=True)
    events.insert(0, "event_id", np.arange(1, len(events) + 1))
    return events


def make_leads(events, rng):
    """Only a contact creates a lead. Status is simulated at the reporting cutoff."""
    leads = events.loc[events.event_type == "contact_seller",
                       ["user_id", "property_id", "event_timestamp"]].copy()
    leads = leads.rename(columns={"event_timestamp": "lead_timestamp"}).reset_index(drop=True)
    leads.insert(0, "lead_id", np.arange(1, len(leads) + 1))
    leads["lead_status"] = rng.choice(["qualified", "unqualified"], len(leads), p=[.65, .35])
    leads.loc[leads.lead_timestamp >= END - pd.Timedelta(days=3), "lead_status"] = "pending"
    return leads


def make_payments(properties, rng):
    """Model seller purchases of listing visibility, independent of seeker activity."""
    size = 750
    plans = rng.choice(list(PLAN_PRICES), size, p=[.7, .3])
    dates = START + pd.to_timedelta(rng.integers(0, DAYS, size), unit="D")
    payments = pd.DataFrame({
        "property_id": rng.choice(properties.property_id, size, replace=False),
        "plan_type": plans,
        "amount_inr": pd.Series(plans).map(PLAN_PRICES),
        "payment_date": dates.strftime("%Y-%m-%d"),
        "payment_status": rng.choice(["success", "failed"], size, p=[.92, .08]),
    }).sort_values("payment_date", kind="stable").reset_index(drop=True)
    payments.insert(0, "payment_id", np.arange(1, size + 1))
    return payments


def generate():
    """Read the unchanged source and return all five tables in load order."""
    if sha256(PROPERTIES.read_bytes()).hexdigest() != PROPERTY_HASH:
        raise ValueError("Expected the original Phase 2 properties.csv. Check the source.")
    properties = pd.read_csv(PROPERTIES, dtype={"bhk": "Int64"})
    return simulate(properties)


def simulate(properties):
    """Apply one set of rules to either local or fully fictional inventory."""
    rng = np.random.default_rng(SEED)
    users = make_users(properties, rng)
    events = make_events(users, properties, rng)
    return {"properties": properties, "users": users, "activity_events": events,
            "leads": make_leads(events, rng), "payments": make_payments(properties, rng)}


def export_tables(tables):
    """Write only the five CSVs for PostgreSQL, Streamlit and Power BI."""
    EXPORTS.mkdir(exist_ok=True)
    for name, frame in tables.items():
        path = EXPORTS / f"{name}.csv"
        if name == "properties":
            path.write_bytes(PROPERTIES.read_bytes())
        else:
            frame.to_csv(path, index=False, lineterminator="\n")
        print(f"{name}: {len(frame):,}")


if __name__ == "__main__":
    from .validate import validate

    tables = generate()
    validate(tables)
    export_tables(tables)
