"""Run with python -m unittest discover -s tests from the repository root."""

import unittest

import pandas as pd

from src.realestate_iq.transforms.clean_properties import (
    CITIES, SOURCE, clean_listings, price_in_rupees, sample_cities,
)


class CleaningTests(unittest.TestCase):
    def test_price_units_and_unknown_labels(self):
        labels = pd.Series(["₹60.0 L", "₹1.25 Cr", "₹95.45 Lacs", "₹55.0k", "Ask", None])
        result = price_in_rupees(labels)
        self.assertEqual(result.iloc[:4].tolist(), [6_000_000, 12_500_000, 9_545_000, 55_000])
        self.assertTrue(result.iloc[4:].isna().all())

    def test_optional_bhk_and_rejections(self):
        raw = pd.DataFrame({
            "Location": ["Pune"] * 6 + ["Thane"],
            "Property Title": [
                f"{kind} Flat for sale in Pune"
                for kind in ["2 BHK", "2.5 BHK", "1 RK", "5+ BHK", "Shop", "1 BHK", "3 BHK"]
            ],
            "Price": ["₹60 L"] * 7,
            "Total_Area": ["1000"] * 7,
            "Price_per_SQFT": ["6000"] * 5 + ["60", "6000"],
        })
        raw = pd.concat([raw, raw.iloc[[0]]], ignore_index=True)
        valid, audit = clean_listings(raw)
        self.assertEqual(valid["property_id"].tolist(), [1, 2, 3, 4])
        self.assertEqual(valid.iloc[0]["bhk"], 2)
        self.assertTrue(valid["bhk"].iloc[1:].isna().all())
        self.assertEqual(audit.loc["Pune", "duplicate"], 1)
        self.assertEqual(audit.loc["Pune", "price_check_failed"], 1)
        self.assertEqual(audit.loc["Thane", "outside_scope"], 1)

    def test_proportional_sample(self):
        ads = pd.DataFrame({"city": ["A"] * 5 + ["B"] * 3 + ["C"] * 2, "property_id": range(10)})
        first = sample_cities(ads, target=6)
        self.assertEqual(first["city"].value_counts().to_dict(), {"A": 3, "B": 2, "C": 1})
        pd.testing.assert_frame_equal(first, sample_cities(ads.iloc[::-1], target=6))
        pd.testing.assert_frame_equal(ads, sample_cities(ads, target=20))

    def test_tied_remainders_use_alphabetical_order(self):
        ads = pd.DataFrame({"city": ["A"] * 6 + ["B"] * 3 + ["C"], "property_id": range(10)})
        # Quotas are 3.6, 1.8 and 0.6. B gets the first spare row, then A wins the tie.
        result = sample_cities(ads, target=6)
        self.assertEqual(result["city"].value_counts().to_dict(), {"A": 4, "B": 2})

    @unittest.skipUnless(SOURCE.exists(), "Local version 2 listing file required")
    def test_reviewed_source(self):
        raw = pd.read_csv(SOURCE, dtype="string")
        eligible, audit = clean_listings(raw)
        sample = sample_cities(eligible)
        self.assertEqual((len(raw), len(eligible), len(sample)), (14_528, 14_398, 7_500))
        self.assertEqual(audit["price_check_failed"].sum(), 115)
        self.assertEqual(set(sample["city"]), CITIES)
        self.assertTrue(sample["property_id"].is_unique)
        self.assertTrue(sample[["asking_price_inr", "area_sqft"]].gt(0).all().all())
        self.assertEqual(sample["bhk"].isna().sum(), 456)
        self.assertEqual(list(sample), ["property_id", "city", "asking_price_inr", "area_sqft", "bhk"])
        quotas = eligible["city"].value_counts(normalize=True) * len(sample)
        self.assertLess((sample["city"].value_counts() - quotas).abs().max(), 1)
