"""Prepare the seven-city sale listing sample from rakkesharv's Kaggle v2 CSV."""

import hashlib
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[3]
SOURCE = ROOT / "data/raw/Real Estate Data V21.csv"
SOURCE_SHA256 = "23138706c385830ab2861aea37bc7cdabd673f653a668e6ba9e5ba8001534f32"
CITIES = {"Bangalore", "Chennai", "Hyderabad", "Kolkata", "Mumbai", "New Delhi", "Pune"}
TARGET = 7_500
SEED = 42


def price_in_rupees(prices: pd.Series) -> pd.Series:
    """Convert source price labels to whole INR. Leave unknown formats missing."""
    parts = prices.str.strip().str.extract(r"^₹(\d+(?:\.\d{1,2})?)\s*(Lacs|L|Cr|k)?$")
    scale = parts[1].fillna("").map({"L": 100_000, "Lacs": 100_000,
                                    "Cr": 10_000_000, "k": 1_000, "": 1})
    rupees = (pd.to_numeric(parts[0]) * scale).round(2)
    return rupees.where(rupees.mod(1).eq(0)).astype("Int64")


def clean_listings(raw: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Keep eligible sale ads and count the first reason for each exclusion."""
    title = raw["Property Title"].str.strip()
    city = raw["Location"].str.split(",").str[-1].str.strip()
    price = price_in_rupees(raw["Price"])
    area = pd.to_numeric(raw["Total_Area"], errors="coerce")
    unit_price = pd.to_numeric(raw["Price_per_SQFT"], errors="coerce")
    # Keep only explicit whole BHK values. A studio or 2.5 BHK is not a 2 BHK.
    bhk = title.str.extract(r"^([1-9]\d*) BHK\b", expand=False).astype("Int64")

    # Apply rules in order so each discarded ad is counted once.
    reason = pd.Series("eligible", index=raw.index)
    checks = {
        "duplicate": raw.duplicated(),
        "outside_scope": ~city.isin(CITIES),
        "non_residential_or_unclear": (
            ~title.str.contains(r"\b(?:Flat|Villa|Independent House) for sale in ", na=False)
            | title.str.startswith("Shop", na=False)
        ),
        "invalid_price_or_area": price.isna() | price.le(0) | area.isna() | area.le(0),
        "price_check_failed": unit_price.isna() | (area * unit_price - price).abs().gt(price * 0.05),
    }
    for label, failed in checks.items():
        reason.loc[reason.eq("eligible") & failed] = label

    # Use one-based source record numbers as stable IDs without exposing ad text.
    listings = pd.DataFrame({
        "property_id": raw.index + 1,
        "city": city,
        "asking_price_inr": price,
        "area_sqft": area,
        "bhk": bhk,
    })
    audit = pd.crosstab(city.fillna("Unknown"), reason)
    audit.index.name = "city"
    audit["raw_rows"] = audit.sum(axis=1)
    return listings.loc[reason.eq("eligible")], audit


def sample_cities(listings: pd.DataFrame, target: int = TARGET) -> pd.DataFrame:
    """Keep city proportions by rounding down and allocating the remaining seats."""
    if len(listings) <= target:
        return listings.copy()

    counts = listings.groupby("city").size()
    # Integer division keeps tied fractions exact, even for very small cities.
    sizes = (counts * target) // len(listings)
    fractions = (counts * target) % len(listings)
    remainder = target - sizes.sum()
    # Group names start in alphabetical order, which also breaks equal remainders.
    priority = fractions.sort_values(ascending=False, kind="stable")
    sizes.loc[priority.index[:remainder]] += 1

    shuffled = listings.sort_values("property_id").sample(frac=1, random_state=SEED)
    position = shuffled.groupby("city").cumcount()
    selected = shuffled.loc[position < shuffled["city"].map(sizes)]
    return selected.sort_values("property_id")


def main() -> None:
    """Validate the approved file and write a clean CSV and city audit locally."""
    if not SOURCE.is_file():
        raise FileNotFoundError("Place the approved CSV in data/raw. See docs/property_cleaning.md.")
    if hashlib.sha256(SOURCE.read_bytes()).hexdigest() != SOURCE_SHA256:
        raise ValueError("File differs from the reviewed Kaggle v2 CSV. Check the source first.")

    raw = pd.read_csv(SOURCE, dtype="string")
    eligible, audit = clean_listings(raw)
    if len(eligible) < 5_000 or set(eligible["city"]) != CITIES:
        raise ValueError("Insufficient eligible records or city coverage. Review input quality.")
    sample = sample_cities(eligible)
    if len(sample) != min(TARGET, len(eligible)) or not sample["property_id"].is_unique:
        raise ValueError("Unexpected sample size or duplicate IDs.")

    audit["sampled"] = sample["city"].value_counts().reindex(audit.index, fill_value=0)
    output = ROOT / "data/processed"
    output.mkdir(parents=True, exist_ok=True)
    sample.to_csv(output / "properties.csv", index=False, lineterminator="\n")
    audit.to_csv(output / "property_audit.csv", lineterminator="\n")
    print(f"{len(raw):,} raw ads -> {len(eligible):,} eligible -> {len(sample):,} sampled")
    print(audit.to_string())
    print(f"Missing whole-number BHK in sample: {sample['bhk'].isna().sum():,}")


if __name__ == "__main__":
    main()
