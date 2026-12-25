"""Phase 3 checks. Run after generating the five exports."""

import unittest

import pandas as pd

from src.realestate_iq.simulation.generate import EXPORTS, PROPERTIES, generate
from src.realestate_iq.simulation.validate import read_exports, validate


@unittest.skipUnless(PROPERTIES.is_file(), "Phase 2 sample required")
class MarketplaceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tables = generate()
        cls.events = cls.tables["activity_events"]
        cls.users = cls.tables["users"]

    def test_csv_round_trip_and_repeat_generation(self):
        validate(self.tables)
        validate(read_exports())
        for name, frame in self.tables.items():
            actual = (EXPORTS / f"{name}.csv").read_bytes()
            self.assertEqual(actual, frame.to_csv(index=False, lineterminator="\n").encode())

    def test_funnel(self):
        stages = self.events.groupby("event_type").session_id.nunique()
        self.assertTrue(0.65 < stages.property_view / stages.search < 0.90)
        self.assertTrue(0.10 < stages.contact_seller / stages.property_view < 0.25)
        self.assertTrue(1000 <= len(self.tables["leads"]) <= 2000)
        self.assertTrue(500 <= len(self.tables["payments"]) <= 1000)
        self.assertTrue(27000 <= len(self.events) <= 33000)
        self.assertLess(self.tables["leads"].user_id.nunique(), len(self.users))
        contacts = self.events.query("event_type == 'contact_seller'")
        saved = self.events.query("event_type == 'shortlist'")
        with_save = contacts.session_id.isin(saved.session_id)
        self.assertTrue(with_save.any() and not with_save.all())

    def test_simulated_may_drop(self):
        visits = self.events.merge(self.users, on="user_id", validate="many_to_one")
        visits["month"] = visits.event_timestamp.dt.month
        contacts = visits[visits.event_type == "contact_seller"]
        self.assertEqual(set(visits.month), set(range(1, 7)))
        self.assertGreater((visits.month == 5).sum(), (visits.month == 4).sum())
        self.assertLess((contacts.month == 5).sum(), (contacts.month == 4).sum())
        group = ["month", "device_type"]
        conversion = contacts.groupby(group).user_id.nunique() / visits.groupby(group).user_id.nunique()
        decline = conversion.loc[4] - conversion.loc[5]
        self.assertGreater(decline.mobile, decline.desktop)
        self.assertGreater(decline.desktop, 0)

    def test_simulated_city_pressure(self):
        active = self.users[self.users.user_id.isin(self.events.user_id)]
        ratios = active.preferred_city.value_counts() / self.tables["properties"].city.value_counts()
        self.assertEqual(set(ratios.nlargest(2).index), {"Hyderabad", "Mumbai"})
        self.assertGreater(ratios["Mumbai"], 1.5 * ratios.median())

    def test_invalid_data_is_rejected(self):
        for table, column, bad_value in [
            ("leads", "lead_timestamp", self.events.event_timestamp.iloc[0]),
            ("payments", "amount_inr", 0),
            ("payments", "payment_status", "unknown"),
            ("activity_events", "user_id", -1),
            ("activity_events", "event_timestamp", self.events.event_timestamp.iloc[-1]),
            ("users", "user_id", 2),
        ]:
            with self.subTest(table=table, column=column):
                modified = self.tables[table].copy()
                modified.loc[0, column] = bad_value
                with self.assertRaises(ValueError):
                    validate({**self.tables, table: modified})
