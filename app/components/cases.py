"""Case notes always use their original comparison windows."""

from html import escape

import streamlit as st

from app.components import ui
from src.realestate_iq.analytics.dashboard import ALL, april_may, demand_by_city


def comparison(events, leads):
    """Report the change in people, visits and enquiries using the same device cohorts."""
    stats = april_may(events, leads)
    if stats.isna().any().any() or not stats["Enquiries"].gt(0).all():
        st.info("The case requires complete April and May activity for both devices.")
        return
    april = stats.xs("2025-04", level=1)
    may = stats.xs("2025-05", level=1)
    change = may - april
    before, after = april.loc[ALL], may.loc[ALL]
    growth = 100 * (after["Active users"] / before["Active users"] - 1)
    loss = 100 * (after.Enquiries / before.Enquiries - 1)
    delta = change.loc[ALL, "User conversion"]
    rows = []
    for device in [ALL, "mobile", "desktop"]:
        old, new = april.loc[device], may.loc[device]
        label = "All devices" if device == ALL else device.title()
        row = f"<td>{label}</td><td>{old.Enquiries:.0f} → {new.Enquiries:.0f}</td>"
        for metric in ["User conversion", "Search to view", "View to contact"]:
            row += f"<td>{old[metric]:.2f}% → {new[metric]:.2f}%</td>"
        rows.append("<tr>" + row + "</tr>")
    st.html(f"""<div class="case"><div class="eyebrow">Simulated case · April vs May 2025 · fixed comparison</div>
        <h3>Traffic rose while enquiries fell</h3>
        <p>Active users rose from <strong>{before['Active users']:,.0f} to {after['Active users']:,.0f}
        ({growth:+.2f}%)</strong>. Enquiries changed by <strong>{loss:+.2f}%</strong>
        and user conversion by <strong>{delta:+.2f} percentage points</strong>.</p>
        <div class="compare"><table><thead><tr><th>April → May</th><th>Enquiries</th>
        <th>User conversion</th><th>Search → view</th><th>View → contact</th></tr></thead>
        <tbody>{''.join(rows)}</tbody></table></div>
        <p>Mobile lost <strong>{-change.loc['mobile', 'Enquiries']:.0f} enquiries</strong> while desktop gained
        {change.loc['desktop', 'Enquiries']:.0f}. Mobile view-to-contact conversion fell by
        {-change.loc['mobile', 'View to contact']:.2f} points. Review contact completion by device first.</p>
        <div class="limit">User conversion counts people. The two stage rates count sessions.
        This pattern was simulated deliberately. No interface errors were recorded.</div></div>""")


def case_notes(properties, users, events, leads):
    """Summarize both cases without tying seeker behavior to seller payments."""
    stats = april_may(events, leads)
    pressure = demand_by_city(properties, users, events).sort_values("ratio", ascending=False)
    if stats.isna().any().any() or len(pressure) < 2:
        st.info("The full simulation is required for the case summaries.")
        return
    change = stats.xs("2025-05", level=1) - stats.xs("2025-04", level=1)
    first, second = pressure.index[:2]
    left, right = st.columns(2)
    with left, st.container(key="panel_case_a"):
        st.html(f"""<div class="case"><div class="eyebrow">Case A · simulated · April to May</div>
        <h3>More visitors, fewer enquiries</h3>
        <p>May gained <strong>{change.loc[ALL,'Active users']:,.0f} active users</strong> but lost
        <strong>{-change.loc[ALL,'Enquiries']:.0f} enquiries</strong>. Mobile accounted for
        {-change.loc['mobile','Enquiries']:.0f} lost contacts, offset by
        {change.loc['desktop','Enquiries']:.0f} more on desktop.</p>
        <ul><li>Measure mobile form starts, errors and completed contacts.</li>
        <li>Compare new and returning visitors before changing the contact flow.</li></ul>
        <div class="limit">The generator reduced contact probability. The data cannot identify
        a technical fault or prove that promotions influenced conversion.</div></div>""")
    with right, st.container(key="panel_case_b"):
        st.html(f"""<div class="case"><div class="eyebrow">Case B · {'simulated' if ui.is_demo() else 'mixed data'} · January to June</div>
        <h3>High interest per sampled listing</h3>
        <p><strong>{escape(first)} ({pressure.loc[first,'ratio']:.3f})</strong> and
        <strong>{escape(second)} ({pressure.loc[second,'ratio']:.3f})</strong> led on distinct
        simulated seekers per listing. {escape(first)} had just
        {pressure.loc[first,'listings']:,} ads in the sample.</p>
        <ul><li>Verify active inventory and remove duplicate ads by locality.</li>
        <li>Prioritize seller outreach in underserved budget and BHK groups.</li></ul>
        <div class="limit">City preferences were deliberately weighted. Sample coverage
        can affect rankings and cannot prove a housing shortage.</div></div>""")
