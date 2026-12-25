"""In-memory demo inventory. No external files or connections are used."""

import numpy as np
import pandas as pd

from .generate import simulate


def demo_tables():
    """Use fictional city mixes and prices, then run the same marketplace rules."""
    rng = np.random.default_rng(7)
    cities = ["Bangalore", "Chennai", "Hyderabad", "Kolkata", "Mumbai", "New Delhi", "Pune"]
    counts = [1800, 1000, 450, 800, 650, 1300, 1500]
    rates = [7500, 6000, 6500, 5000, 14000, 9500, 7000]
    size = sum(counts)
    bedrooms = rng.choice([1, 2, 3, 4, 5], size, p=[.16, .44, .30, .08, .02])
    area = ((300 + 375 * bedrooms) * rng.lognormal(0, .2, size)).round().astype(int)
    price = area * np.repeat(rates, counts) * rng.lognormal(0, .35, size)
    ads = pd.DataFrame({
        "property_id": np.arange(1, size + 1),
        "city": np.repeat(cities, counts),
        "asking_price_inr": price.round(-3).astype(int),
        "area_sqft": area,
        "bhk": pd.array(bedrooms, dtype="Int64"),
    })
    # Exercise the same Unknown filter without copying any missing-value positions.
    ads.loc[rng.choice(size, 456, replace=False), "bhk"] = pd.NA
    return simulate(ads)
