"""Small, consistent Plotly charts with units and category labels."""

from html import escape

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

NAVY = "#214C72"
TEAL = "#09877E"
LIGHT = "#83B6C9"
GRID = "#E9EFF5"
INK = "#183751"
CORAL = "#BE5949"


def panel_title(title, detail):
    st.html(f'<div class="panel-title">{escape(title)}</div>'
            f'<div class="panel-sub">{escape(detail)}</div>')


def draw(key, title, detail, fig, height=229):
    with st.container(key=f"panel_{key}"):
        panel_title(title, detail)
        if fig is None:
            st.info("No comparable values for these filters.")
            return
        fig.update_layout(
            height=height, margin=dict(l=4, r=12, t=14, b=5),
            plot_bgcolor="white", paper_bgcolor="white", showlegend=False,
            font=dict(family="Segoe UI, Arial, sans-serif", size=12, color=INK),
            hoverlabel=dict(bgcolor="#112F49", font_color="white", bordercolor="#112F49"),
        )
        fig.update_xaxes(automargin=True, fixedrange=True, zeroline=False)
        fig.update_yaxes(automargin=True, fixedrange=True, zeroline=False)
        st.plotly_chart(fig, key=key, theme=None, width="stretch", alt=title,
                        config={"displayModeBar": False, "responsive": True})


def bars(series, unit, fmt=lambda x: f"{x:,.0f}", color=NAVY, *, dots=False, sort=True, extra=None):
    """Horizontal labels stay readable for long city names and one-category filters."""
    data = series.dropna()
    if data.empty:
        return None
    if sort:
        data = data.sort_values(ascending=False, kind="stable")
    labels = [str(s) for s in data.index]
    values = data.to_list()
    texts = [fmt(x) for x in values]
    hover = [f"<b>{escape(str(label))}</b><br>{unit} · {text}" +
             (f"<br>{extra[key]}" if extra is not None else "")
             for key, label, text in zip(data.index, labels, texts)]
    fig = go.Figure()
    if dots:
        for name, value in zip(labels, values):
            fig.add_shape(type="line", x0=0, x1=value, y0=name, y1=name, layer="below",
                          line=dict(color="#A1D7D1", width=4))
        fig.add_scatter(x=values, y=labels, mode="markers+text", marker=dict(size=11, color=color),
                        text=texts, textposition="middle right", textfont_size=12,
                        hovertext=hover, hovertemplate="%{hovertext}<extra></extra>", cliponaxis=False)
    else:
        fig.add_bar(x=values, y=labels, orientation="h", marker_color=color, marker_cornerradius=4,
                    width=.55 if len(labels) >= 5 else .38, text=texts, textposition="outside",
                    textfont=dict(color=INK, size=12), cliponaxis=False,
                    hovertext=hover, hovertemplate="%{hovertext}<extra></extra>")
    space = 1.34 if max(map(len, texts)) > 7 else 1.24
    fig.update_xaxes(range=[0, max(1, max(values) * space)], showticklabels=False,
                     showgrid=True, gridcolor=GRID, nticks=5)
    pad = max(.55, (3 - len(labels)) / 2 + .4)
    fig.update_yaxes(type="category", categoryorder="array", categoryarray=labels,
                     range=[len(labels) - 1 + pad, -pad], showgrid=False, ticks="outside",
                     ticklen=6, tickcolor="white")
    return fig


def monthly(series, unit, *, color=TEAL, money=False, growth=False):
    """Plot exact monthly observations. A single selected month is a labeled point."""
    if not series.notna().any():
        return None
    labels = [pd.Timestamp(m + "-01").strftime("%b") for m in series.index]
    vals = series.tolist()
    if growth:
        texts = [f"{v:+.2f}%" if pd.notna(v) else "" for v in vals]
    else:
        texts = [f"₹{v / 100000:.2f}L" if money else f"{v:,.0f}" for v in vals]
    hover = "<b>%{x} 2025</b><br>" + unit + " · %{text}<extra></extra>"
    fig = go.Figure()
    if growth:
        fig.add_bar(x=labels, y=vals, text=texts, textposition="outside", width=.52,
                    marker_color=[CORAL if v < 0 else TEAL for v in vals],
                    marker_cornerradius=4, hovertemplate=hover, cliponaxis=False)
        fig.add_hline(y=0, line_width=1, line_color="#90A5B8")
        fig.update_yaxes(ticksuffix="%", range=[min(0, series.min() * 1.34), max(0, series.max() * 1.6)])
    else:
        fig.add_scatter(x=labels, y=vals, mode="lines+markers+text",
                        line=dict(width=3, color=color), marker=dict(size=9, color=color,
                        line=dict(width=2, color="white")), fill="tozeroy" if len(labels) > 1 else None,
                        fillcolor="rgba(13,142,128,.08)" if color == TEAL else "rgba(33,76,114,.07)",
                        text=texts, textposition="top center", hovertemplate=hover.replace("%{text}", "₹%{y:,.0f}") if money else hover,
                        cliponaxis=False)
        fig.update_yaxes(range=[0, max(1, series.max() * 1.25)], tickformat="~s",
                         tickprefix="₹" if money else "")
    border = .55 if money or growth else .35
    fig.update_xaxes(type="category", showgrid=False, range=[-border, len(labels) - 1 + border])
    fig.update_yaxes(showgrid=True, gridcolor=GRID, nticks=5)
    return fig


def configurations(medians):
    """Unknown is a separate BHK group and never a zero-bedroom property."""
    if medians.empty:
        return None
    values = medians / 100_000
    labels = ["?" if x == "Unknown" else x for x in medians.index]
    fig = go.Figure(go.Bar(
        x=labels, y=values, customdata=medians.index,
        marker_color=[LIGHT if x == "?" else NAVY for x in labels], marker_cornerradius=4,
        width=.6 if len(labels) > 3 else .28,
        hovertemplate="<b>BHK · %{customdata}</b><br>Median ask · ₹%{y:,.2f} lakh<extra></extra>",
        text=[f"{v:g}" for v in values], textposition="outside", cliponaxis=False))
    fig.update_xaxes(type="category", showgrid=False, title="BHK", title_font_size=12)
    fig.update_yaxes(gridcolor=GRID, range=[0, values.max() * 1.2], nticks=5)
    return fig
