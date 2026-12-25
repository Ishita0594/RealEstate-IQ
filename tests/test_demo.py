"""Smoke-test the same three Streamlit pages with no exports or database."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import pandas as pd
from streamlit.testing.v1 import AppTest

from src.realestate_iq.simulation.demo import demo_tables
from src.realestate_iq.simulation.validate import validate

ROOT = Path(__file__).resolve().parents[1]


class DemoTests(unittest.TestCase):
    def test_inventory_and_journeys(self):
        tables = demo_tables()
        validate(tables)
        for name, second in demo_tables().items():
            pd.testing.assert_frame_equal(tables[name], second)
        pay = tables["payments"]
        self.assertEqual(pay.loc[pay.payment_status == "success", "amount_inr"].sum(), 895318)
        self.assertEqual(len(tables["activity_events"]), 30812)

    def test_demo_pages_and_filters(self):
        cases = [
            ("market", 5, ["7,500", "7", "₹85.33 lakh", "₹8,258"], "Hyderabad", "Unknown"),
            ("customers", 5, ["3,463", "1,280", "69.22%", "12.37%"], "2025-05", "mobile"),
            ("revenue", 4, ["₹8.95 lakh", "682", "90.93%", "750"], "2025-05", "spotlight"),
        ]
        with TemporaryDirectory() as folder, patch("app.components.ui.EXPORTS", Path(folder)), \
                patch("psycopg.connect", side_effect=AssertionError("Unexpected database access")), \
                patch("app.components.ui.read_tables", side_effect=AssertionError("Unexpected CSV read")):
            for page, charts, expected, first, second in cases:
                with self.subTest(page=page):
                    app = AppTest.from_file(str(ROOT / "streamlit_app.py"), default_timeout=90).run()
                    if page != "market":
                        app.switch_page(f"app/pages/{page}.py").run()
                    initial = self.check_page(app, charts)
                    self.assertEqual(initial, expected)
                    app.selectbox[0].select(first).run()
                    filtered = self.check_page(app, charts)
                    self.assertNotEqual(initial, filtered)
                    app.selectbox[1].select(second).run()
                    self.assertNotEqual(self.check_page(app, charts), filtered)
                    app.selectbox[0].set_value(None).run()
                    self.assertTrue(app.info)
                    app.button[0].click().run()
                    self.assertEqual(self.check_page(app, charts), expected)

            (Path(folder) / "users.csv").touch()
            app = AppTest.from_file(str(ROOT / "streamlit_app.py")).run()
            self.assertIn("Missing data/exports", app.error[0].value)

    def check_page(self, app, charts):
        """Read the rendered cards and check the disclosure and chart count."""
        import re

        self.assertFalse(app.exception)
        html = "".join(item.proto.body for item in app.get("html"))
        self.assertIn("Demo · All data simulated", html)
        self.assertIn("Developed by Ishita Jain", html)
        self.assertEqual(len(app.get("plotly_chart")), charts)
        return re.findall(r'<div class="kpi-value">([^<]+)</div>', html)
