"""Supply and asking prices in the historical listing sample."""

from html import escape

import streamlit as st

from app.components import charts as ch
from app.components import ui
from src.realestate_iq.analytics.dashboard import ALL, demand_by_city, market_summary, select

properties, users, events, _, _ = ui.data()
bhks = sorted(properties.bhk_group.unique(), key=lambda x: 99 if x == "Unknown" else int(x))
city, bhk = ui.filters("market", {
    "City": (sorted(properties.city.unique()), "All cities"),
    "BHK": (bhks, "All configurations"),
}, "BHK filters listing and price metrics. Seekers per listing uses all configurations in each city.")
ui.heading("Market & Executive Overview", "Synthetic demo" if ui.is_demo() else "Historical Kaggle ads")
ui.check_selection([city, bhk])

city_ads = select(properties, "city", city)
ads = select(city_ads, "bhk_group", bhk)
total, cities, median, average = market_summary(ads)
ui.cards([
    ("Property listings", f"{total:,}", "Simulated sample" if ui.is_demo() else "Historical sample", "building"),
    ("Cities", f"{cities:,}", "Represented in selection", "city"),
    ("Median asking price", ui.rupees(median), "Per listing", "money"),
    ("Average price / sq ft", ui.rupees(average), "Mean of listing rates", "area"),
])
if ads.empty:
    st.info("No sampled listings match this combination. Try another city or BHK.")
by_city = ads.groupby("city")
inventory = by_city.size()
medians = by_city.asking_price_inr.median()
unit = by_city.per_sqft.mean()
bhk_prices = ads.groupby("bhk_group").asking_price_inr.median().reindex(bhks).dropna()
pressure = demand_by_city(properties, users, events).loc[city_ads.city.unique()]
details = {k: f"{row.seekers:,.0f} seekers · {row.listings:,.0f} ads" for k, row in pressure.iterrows()}

left, right = st.columns(2)
with left:
    ch.draw("inventory", "Property inventory by city", "Sampled listings · count",
            ch.bars(inventory, "Listings"))
with right:
    ch.draw("demand", "Active seekers per listing", "Simulated seekers (Jan–Jun 2025) ÷ ads · all BHK",
            ch.bars(pressure.ratio, "Seekers per ad", lambda v: f"{v:.3f}",
                    ch.TEAL, dots=True, extra=details))
if not ads.empty:
    leader = escape(str(inventory.idxmax()))
    top = escape(str(pressure.ratio.idxmax()))
    if city == ALL:
        ui.note(f"<b>{leader}</b> has the most listings in this selection "
                f"({inventory.max():,}). <b>{top}</b> leads on interest across all BHK types "
                f"({pressure.ratio.max():.2f} seekers per ad).")
    else:
        ui.note(f"<b>{leader}</b> accounts for {100 * len(city_ads) / len(properties):.1f}% "
                f"of the sample across all BHK types. The selected median ask is "
                f"<b>{ui.rupees(median)}</b>.")

    left, right = st.columns(2)
    with left:
        ch.draw("city_price", "Median asking price by city", "INR · asking prices",
                ch.bars(medians, "Median ask", ui.rupees, ch.TEAL))
    with right:
        ch.draw("bhk_price", "Median asking price by BHK", "₹ lakh · ? means unknown configuration",
                ch.configurations(bhk_prices))
    left, right = st.columns(2)
    with left:
        ch.draw("unit_price", "Average asking price per sq ft", "INR per sq ft · each listing weighted equally",
                ch.bars(unit, "INR per sq ft", lambda v: f"₹{v:,.2f}"))
    with right:
        with st.container(key="panel_market_notes"):
            st.html(f"""<div class="case"><div class="eyebrow">Reading the sample</div>
            <h3>What the numbers represent</h3>
            <p><strong>{ads.bhk.isna().sum():,} of {total:,} ads</strong> in this selection lack
            a whole-number BHK. They remain in the sample as Unknown.</p>
            <p>{"Demo asking prices are simulated." if ui.is_demo() else "Asking prices come from historical Kaggle ads."} They cannot establish current values
            or completed sale prices. Reported floor area may vary in definition.</p>
            <div class="limit">The ratio uses simulated preferred cities and sampled ads.
            It cannot establish a citywide housing shortage.</div></div>""")
