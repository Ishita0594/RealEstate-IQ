"""Shared Streamlit controls and presentation for the three pages."""

from base64 import b64encode
from html import escape

import pandas as pd
import streamlit as st

from src.realestate_iq.analytics.dashboard import ALL, EXPORTS, FILES, prepare_tables, read_tables
from src.realestate_iq.simulation.demo import demo_tables


ICONS = {
    "building": "M3 21h18M5 21V4h10v17m0-12h5v12M8 8h1m3 0h.2M8 12h1m3 0h.2M8 16h1m3 0h.2",
    "city": "M3 21V9l6-4v16m0-11 6-7v18m0-10h6v10M2 21h20",
    "money": "M6 4h13M6 9h13M7 4h3a5 5 0 0 1 0 10H7l8 7",
    "area": "M3 9V3h6m6 0h6v6m0 6v6h-6m-6 0H3v-6M3 3l6 6m6 6 6 6",
    "users": "M16 21v-2a5 5 0 0 0-5-5H7a5 5 0 0 0-5 5v2M9 10a4 4 0 1 0 0-8 4 4 0 1 0 0 8M16 3a4 4 0 0 1 0 7m2 5q4 0 4 6",
    "chat": "M3 4h18v13H9l-6 4zM7 9h10M7 13h6",
    "return": "M3 10a9 9 0 1 1 2 8M3 4v6h6",
    "rate": "M4 20 20 4M7 10a3 3 0 1 0 0-6 3 3 0 1 0 0 6m10 10a3 3 0 1 0 0-6 3 3 0 1 0 0 6",
    "check": "M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0M8 12l3 3 5-6",
    "card": "M2 5h20v14H2zM2 10h20m-16 5h4",
    "date": "M3 5h18v16H3zM3 10h18M8 3v4m8-4v4",
    "idea": "M9 18c0-4-4-4-4-9a7 7 0 0 1 14 0c0 5-4 5-4 9H9m1 3h4",
}


def svg_image(svg, size):
    """Use a local image because Streamlit sanitizes inline SVG elements."""
    encoded = b64encode(svg.encode()).decode()
    return f'<img alt="" width="{size}" height="{size}" src="data:image/svg+xml;base64,{encoded}">'


def icon(name, color="#087f79"):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" '
           f'stroke="{color}" stroke-width="1.8" stroke-linecap="round" '
           f'stroke-linejoin="round"><path d="{ICONS[name]}"/></svg>')
    return svg_image(svg, 19)


@st.cache_data(show_spinner="Preparing the dashboard…")
def cached_tables(file_versions):
    """Cache by file modification times so refreshed exports are picked up."""
    if not file_versions:
        tables = demo_tables()
        return prepare_tables(*(tables[name] for name in FILES))
    return read_tables()


def is_demo():
    """A clean checkout has no local exports. Never mix the two sources."""
    return not any((EXPORTS / f"{name}.csv").is_file() for name in FILES)


def data():
    missing = [f"{name}.csv" for name in FILES if not (EXPORTS / f"{name}.csv").is_file()]
    if len(missing) == len(FILES):
        return cached_tables(())
    if missing:
        st.error("Missing data/exports files — " + ", ".join(missing) + ". See README for setup.")
        st.stop()
    versions = tuple((EXPORTS / f"{name}.csv").stat().st_mtime_ns for name in FILES)
    return cached_tables(versions)


def sidebar(pages, current):
    with st.sidebar:
        logo = svg_image("""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 40 40" aria-hidden="true">
        <rect width="40" height="40" rx="11" fill="#52decb"/>
        <path d="M9 30V17l7-4v17m4 0V9l10 5v16" stroke="#0f3046" stroke-width="3.1"
        fill="none" stroke-linejoin="round"/></svg>""", 39)
        st.html(f"""<div class="brand">{logo}<b>RealEstate <span>IQ</span></b></div>
        <div class="sources">Developed by Ishita Jain<br>
        <strong>{'Demo · All data simulated' if is_demo() else 'Local · Historical ads + simulation'}</strong></div>
        <div class="small-label">Workspace</div>""")
        for page in pages:
            if page.url_path == current.url_path:
                with st.container(key="active_link"):
                    st.page_link(page, width="stretch")
            else:
                st.page_link(page, width="stretch")


def reset_filters(keys):
    for key in keys:
        st.session_state[key] = ALL


def filters(page, controls, scope):
    """Each select box supports all values, one value or a cleared selection."""
    keys = [f"{page}_{field}" for field in controls]
    selected = []
    with st.sidebar:
        st.html('<div class="rule"></div><div class="small-label">Filters</div>')
        for key, (label, (choices, all_label)) in zip(keys, controls.items()):
            if key not in st.session_state:
                st.session_state[key] = ALL
            selected.append(st.selectbox(
                label, [ALL, *choices], key=key, index=None, placeholder="Select a value",
                format_func=lambda value, text=all_label: option_label(value, text),
            ))
        st.button("Reset filters", icon=":material/refresh:", key=f"{page}_reset",
                  on_click=reset_filters, args=(keys,), width="stretch")
        st.html(f'<div class="scope">{scope}</div>')
        source = (
            "All listings and asking prices in this demo are fictional."
            if is_demo() else
            'Historical ads from <a href="https://www.kaggle.com/datasets/rakkesharv/real-estate-data-from-7-indian-cities/versions/2">Kaggle</a>.'
        )
        st.html(f"""<div class="rule"></div><div class="small-label">Data notes</div>
        <div class="sources">{source}<br>Users, activity, leads and seller payments
        are simulated for Jan–Jun 2025.<br><br>
        RealEstate IQ is an independent analytics portfolio project combining historical property listings with simulated marketplace activity to demonstrate business intelligence and product analytics.</div>""")
    return selected


def option_label(value, all_label):
    if value == ALL:
        return all_label
    if all_label == "All months":
        return pd.Timestamp(value + "-01").strftime("%B %Y")
    if all_label == "All configurations" and value != "Unknown":
        return f"{value} BHK"
    return value[:1].upper() + value[1:]


def heading(title, detail):
    st.html(f"""<div class="heading"><div><div class="eyebrow">Marketplace Business & Product Intelligence</div>
    <h1>{escape(title)}</h1></div>
    <div class="period">{icon('date')} {escape(detail)} &nbsp;·&nbsp; INR</div></div>""")


def cards(items):
    parts = []
    for label, value, note, glyph in items:
        color = "#325987" if len(parts) % 2 else "#087f79"
        parts.append(f"""<div class="kpi"><div class="tile">{icon(glyph, color)}</div>
        <div class="kpi-label">{escape(label)}</div><div class="kpi-value">{escape(value)}</div>
        <div class="kpi-note">{escape(note)}</div></div>""")
    st.html('<div class="kpis">' + "".join(parts) + "</div>")


def note(text):
    st.html(f'<div class="note">{icon("idea")}<div>{text}</div></div>')


def rupees(value):
    if pd.isna(value):
        return "—"
    if abs(value) >= 10_000_000:
        return f"₹{value / 10_000_000:.2f} crore"
    if abs(value) >= 100_000:
        return f"₹{value / 100_000:.2f} lakh"
    return f"₹{value:,.0f}"


def percentage(value):
    return "—" if pd.isna(value) else f"{value:.2f}%"


def period(month):
    return "Simulation · " + ("Jan–Jun 2025" if month in (ALL, None) else option_label(month, "All months"))


def check_selection(values):
    if None in values:
        st.info("Choose a value for each filter or select Reset filters to see the full report.")
        st.stop()
