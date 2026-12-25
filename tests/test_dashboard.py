"""Check the Streamlit pages without a database, plus the saved Phase 4 benchmarks."""

from pathlib import Path
import re
import unittest
from unittest.mock import patch

import pandas as pd
from streamlit.testing.v1 import AppTest

from src.realestate_iq.analytics import dashboard as d

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "data/analytics"


def cards(app):
    html = "".join(item.proto.body for item in app.get("html"))
    return re.findall(r'<div class="kpi-value">([^<]+)</div>', html)


def sql_result(number):
    path, = RESULTS.glob(f"{number:02}_*.csv")
    return pd.read_csv(path)


@unittest.skipUnless((d.EXPORTS / "payments.csv").exists(), "Requires Phase 3 CSVs")
class DashboardTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p, cls.u, cls.e, cls.leads, cls.pay = d.read_tables()

    def open_page(self, page):
        app = AppTest.from_file(str(ROOT / "streamlit_app.py"), default_timeout=30).run()
        if page != "market":
            app.switch_page(f"app/pages/{page}.py").run()
        self.assertFalse(app.exception)
        return app

    def test_all_pages_without_postgres(self):
        with patch("psycopg.connect", side_effect=AssertionError("Unexpected database access")):
            for page, chart_count, expected in [
                ("market", 5, ["7,500", "7", "₹63.00 lakh", "₹8,181"]),
                ("customers", 5, ["3,463", "1,291", "69.22%", "12.47%"]),
                ("revenue", 4, ["₹8.96 lakh", "682", "90.93%", "750"]),
            ]:
                with self.subTest(page=page):
                    app = self.open_page(page)
                    self.assertEqual(cards(app), expected)
                    self.assertEqual(len(app.get("plotly_chart")), chart_count)
                    app.selectbox[0].set_value(None).run()
                    self.assertFalse(app.exception)
                    self.assertTrue(app.info)
                    app.button[0].click().run()
                    self.assertEqual(cards(app), expected)

    def test_market_selection_and_missing_bhk(self):
        app = self.open_page("market")
        app.selectbox[1].select("Unknown").run()
        self.assertEqual(cards(app)[0], "456")
        app.selectbox[0].select("Mumbai").run()
        self.assertEqual(cards(app)[:2], ["116", "1"])
        app.selectbox[1].select("7").run()
        self.assertFalse(app.exception)
        self.assertEqual(cards(app), ["0", "0", "—", "—"])
        self.assertTrue(app.info)
        app.button[0].click().run()
        app.selectbox[0].select("Hyderabad").run()
        self.assertEqual(cards(app)[:3], ["280", "1", "₹85.00 lakh"])

    def test_may_mobile(self):
        app = self.open_page("customers")
        app.selectbox[0].select("2025-05").run()
        self.assertEqual(cards(app), ["1,564", "167", "69.22%", "6.82%"])
        app.selectbox[1].select("mobile").run()
        self.assertFalse(app.exception)
        self.assertEqual(cards(app)[:2], ["1,099", "87"])
        self.assertEqual(cards(app)[3], "4.99%")
        rate = cards(app)[2]
        app.selectbox[0].select("2025-04").run()
        self.assertEqual(cards(app), ["822", "175", rate, "14.45%"])

    def test_plan_and_prior_month(self):
        app = self.open_page("revenue")
        app.selectbox[1].select("spotlight").run()
        self.assertEqual(cards(app), ["₹4.30 lakh", "215", "93.07%", "231"])
        app.selectbox[0].select("2025-05").run()
        self.assertEqual(cards(app)[0], "₹81,959")
        self.assertIn("+2.50%", app.get("plotly_chart")[1].proto.spec)
        app.selectbox[0].select("2025-01").run()
        self.assertFalse(app.exception)
        self.assertTrue(app.info)
        self.assertEqual(cards(app)[0], "₹89,955")

    def test_empty_and_failure_only(self):
        self.assertIsNone(d.returning_rate(self.e.iloc[:0]))
        self.assertEqual(d.payment_summary(self.pay.iloc[:0]), (0, 0, None, 0))
        failed = self.pay[~self.pay.success]
        self.assertEqual(d.payment_summary(failed), (0, 0, 0, 68))
        self.assertEqual(d.funnel(self.e.iloc[:0]).sum(), 0)
        self.assertTrue(pd.isna(d.revenue_months(failed).growth).all())

    @unittest.skipUnless(RESULTS.is_dir(), "Requires Phase 4 local query outputs")
    def test_phase_four_parity(self):
        inventory = sql_result(1)
        count, cities, median, unit = d.market_summary(self.p)
        self.assertEqual((count, cities), (inventory.listings.sum(), len(inventory)))
        # Global median is not the median of city medians. Check the raw observations.
        self.assertEqual(median, self.p.asking_price_inr.quantile(.5))
        rates = sql_result(3)
        self.assertAlmostEqual(unit, (rates.avg_inr_per_sqft * rates.priced_listings).sum() /
                               rates.priced_listings.sum(), delta=.005)
        for row in sql_result(2).itertuples():
            self.assertEqual(d.market_summary(self.p[self.p.city == row.city])[2], row.median_ask_inr)
        for row in sql_result(4).itertuples():
            self.assertEqual(d.market_summary(self.p[self.p.bhk_group == row.bhk_group])[2],
                             row.median_ask_inr)
        demand = d.demand_by_city(self.p, self.u, self.e)
        for row in sql_result(5).itertuples():
            self.assertAlmostEqual(demand.loc[row.city, "ratio"], row.seekers_per_listing, delta=.0005)
        self.assertEqual(self.e.groupby("month").user_id.nunique().tolist(), sql_result(6).active_users.tolist())
        for row in sql_result(10).itertuples():
            self.assertEqual(self.leads.city.eq(row.city).sum(), row.enquiries)
        sessions = sql_result(8).iloc[0]
        self.assertEqual(d.funnel(self.e).tolist(), [sessions.searches, sessions.views, sessions.contacts])
        totals = d.journey(self.e, self.leads)
        self.assertEqual(totals["Active users"], sql_result(12).active_users[0])
        self.assertEqual(totals["Enquiries"], sql_result(10).enquiries.sum())
        self.assertAlmostEqual(d.returning_rate(self.e), sql_result(12).returning_pct[0], delta=.005)
        self.assertAlmostEqual(totals["Session conversion"], sql_result(8).search_to_contact_pct[0], delta=.005)
        devices = d.device_conversion(self.e, self.leads)
        for row in sql_result(9).itertuples():
            self.assertAlmostEqual(devices.loc[row.device_type, "rate"], row.conversion_pct, delta=.005)
        rev, successes, rate, attempts = d.payment_summary(self.pay)
        plans = sql_result(14)
        self.assertEqual((rev, successes, attempts),
                         (sql_result(13).revenue_inr.sum(), plans.successes.sum(), plans.attempts.sum()))
        self.assertAlmostEqual(rate, 100 * plans.successes.sum() / plans.attempts.sum())
        monthly = d.revenue_months(self.pay)
        for row in sql_result(13).itertuples():
            result = monthly.loc[row.month_start[:7]]
            self.assertEqual(result.revenue, row.revenue_inr)
            if pd.isna(row.growth_pct):
                self.assertTrue(pd.isna(result.growth))
            else:
                self.assertAlmostEqual(result.growth, row.growth_pct, delta=.005)
        for row in plans.itertuples():
            amount, paid, rate, total = d.payment_summary(self.pay[self.pay.plan_type == row.plan_type])
            self.assertEqual((amount, paid, total), (row.revenue_inr, row.successes, row.attempts))
            self.assertAlmostEqual(rate, row.success_pct, delta=.005)
        case = d.april_may(self.e, self.leads)
        for row in sql_result(15).itertuples():
            result = case.loc[(d.ALL if row.device_type == "all" else row.device_type, row.month_start[:7])]
            self.assertEqual((result["Active users"], result.Enquiries), (row.active_users, row.contacts))
            self.assertAlmostEqual(result["User conversion"], row.user_conversion_pct, delta=.005)
            self.assertAlmostEqual(result["View to contact"], row.view_to_contact_pct, delta=.005)
