# components/visuals.py
"""
Plotly chart builders for V1–V4 (plus sparkline + what-if).

Each builder is a pure function: it receives a prepared DataFrame from
data_loader and returns a go.Figure. No Streamlit calls live here — app.py
owns layout — which keeps the visuals testable and re-orderable.

Shared conventions:
  • Every figure starts from T.PLOTLY_LAYOUT, then overrides axis / size /
    legend fields. This keeps fonts, colours and spacing consistent.
  • Colour semantics come from theme: VERMILLION = pressure, DEEP_TEAL =
    target / easing, CITY_COLORS = per-city identity.
  • Reference lines/bands for the RBA 2–3% target are added wherever a
    reader might compare a series against monetary-policy intent.
"""
import pandas as pd
import plotly.graph_objects as go

from components import theme as T
from components import data_loader as dl

def v1_cpi_vs_wpi(df, wage_param_pct=None):
    """
    V1 — Dual-line chart: national CPI YoY vs WPI YoY.

    Parameters
    ----------
    df : DataFrame with columns date, cpi_yoy, wpi_yoy
        Output of dl.cpi_vs_wpi_joined().
    wage_param_pct : float or None
        If provided, draws a horizontal dashed line at this value to
        let users compare a hypothetical wage growth rate against the
        actual CPI trajectory (the sidebar what-if slider feeds this).
    """
    fig = go.Figure()

    # CPI line — red = "the pressure series"
    fig.add_trace(go.Scatter(
        x=df["date"], y=df["cpi_yoy"], mode="lines+markers",
        name="CPI (inflation)",
        line=dict(color=T.CPI_COLOR, width=2.8),
        marker=dict(size=6),
        hovertemplate="<b>%{x|%b %Y}</b><br>CPI: %{y:.1f}%<extra></extra>",
    ))
    # WPI line — blue = "the income series"
    fig.add_trace(go.Scatter(
        x=df["date"], y=df["wpi_yoy"], mode="lines+markers",
        name="WPI (wages)",
        line=dict(color=T.WPI_COLOR, width=2.8),
        marker=dict(size=6),
        hovertemplate="<b>%{x|%b %Y}</b><br>WPI: %{y:.1f}%<extra></extra>",
    ))

    # Shaded RBA target band — visual anchor for "what counts as on-target".
    fig.add_hrect(
        y0=T.RBA_TARGET_LOW, y1=T.RBA_TARGET_HIGH,
        fillcolor=T.DEEP_TEAL, opacity=0.08, line_width=0,
        annotation_text="RBA target 2–3%", annotation_position="top left",
        annotation_font=dict(size=10, color=T.MID_GREY),
    )

    # Optional what-if reference line (only drawn when a value is passed in).
    if wage_param_pct is not None:
        fig.add_hline(
            y=wage_param_pct,
            line=dict(color=T.DEEP_TEAL, width=2, dash="dash"),
            annotation_text=f"Hypothetical wage growth: {wage_param_pct:.1f}%",
            annotation_position="top right",
            annotation_font=dict(size=10, color=T.DEEP_TEAL),
        )

    # Layout: spread theme defaults, then customise this figure's axes.
    layout = dict(T.PLOTLY_LAYOUT)
    layout["yaxis"] = dict(layout["yaxis"], title="Annual % change",
                            ticksuffix="%", zeroline=True,
                            zerolinecolor=T.COOL_GREY, zerolinewidth=1)
    layout["xaxis"] = dict(layout["xaxis"], title=None)
    layout["height"] = 380
    layout["hovermode"] = "x unified"   # single tooltip showing both series
    fig.update_layout(**layout)
    return fig



def v2_city_comparison(df_monthly, highlight_city=None):
    """
    V2 — Multi-line YoY by city, with optional focus highlight.

    The YoY is computed here (not upstream) so callers can pass any
    date-range slice without losing the rolling window.

    Parameters
    ----------
    df_monthly : DataFrame with columns date, city, cpi_index
        From dl.load_cpi_monthly(), optionally pre-filtered by date range.
    highlight_city : str or None
        If set, that city is drawn at full opacity/thicker stroke and
        the rest fade back to 25%. Acts as a "focus + context" pattern.
    """
    d = df_monthly[df_monthly["city"] != "Australia"].copy()
    d = d.sort_values(["city", "date"])
    # 12-month percent change per city. .pct_change(12) on monthly data = YoY.
    d["yoy"] = d.groupby("city")["cpi_index"].pct_change(12) * 100
    d = d.dropna(subset=["yoy"])

    fig = go.Figure()
    # Iterate CITY_COLORS so series order (and thus draw order) is stable.
    for city in T.CITY_COLORS.keys():
        sub = d[d["city"] == city]
        if sub.empty:
            continue
        # When no highlight is set, treat every city as focused.
        is_focus = (highlight_city is None) or (city == highlight_city)
        fig.add_trace(go.Scatter(
            x=sub["date"], y=sub["yoy"], mode="lines",
            name=city,
            line=dict(color=T.CITY_COLORS[city],
                      width=3 if is_focus else 1.4),
            opacity=1.0 if is_focus else 0.25,
            hovertemplate=f"<b>{city}</b><br>%{{x|%b %Y}}<br>"
                          "Annual change: %{y:.1f}%<extra></extra>",
        ))

    # RBA midpoint line — the "where would CPI sit if on target" reference.
    fig.add_hline(y=T.RBA_MIDPOINT,
                  line=dict(color=T.DEEP_TEAL, width=1, dash="dash"),
                  annotation_text="RBA mid 2.5%",
                  annotation_position="bottom right",
                  annotation_font=dict(size=10, color=T.DEEP_TEAL))

    layout = dict(T.PLOTLY_LAYOUT)
    layout["yaxis"] = dict(layout["yaxis"], title="Annual % change",
                            ticksuffix="%")
    layout["xaxis"] = dict(layout["xaxis"], title=None)
    layout["height"] = 380
    layout["hovermode"] = "closest"     # per-trace tooltip; cleaner with 8 lines
    fig.update_layout(**layout)
    return fig


def v3_category_ranking(df, selected_city="Australia"):
    """
    V3 — Horizontal ranked bars of latest YoY % change by group.

    Housing is hard-highlighted in vermillion to reinforce the dashboard's
    central finding (housing pain dominates the basket). Other groups
    are de-emphasised in cool grey.

    Parameters
    ----------
    df : DataFrame from dl.load_cpi_annual_pct().
    selected_city : str
        "Australia" → average across the 8 capitals (cross-city snapshot).
        Otherwise   → that city only.
    """
    latest_date = df["date"].max()
    if selected_city == "Australia":
        # Mean across the 8 capitals — ABS doesn't publish a true national
        # group-level series at this cadence, so the mean is a fair proxy.
        snap = (df[(df["date"] == latest_date)
                   & (df["city"].isin(dl.CITIES))
                   & (df["group"].isin(dl.TOP_LEVEL_GROUPS))]
                .groupby("group", as_index=False)["annual_pct"].mean())
    else:
        snap = df[(df["date"] == latest_date)
                  & (df["city"] == selected_city)
                  & (df["group"].isin(dl.TOP_LEVEL_GROUPS))].copy()

    # Ascending sort → smallest at the bottom, largest at the top of the bar.
    snap = snap.sort_values("annual_pct", ascending=True)
    colors = [T.VERMILLION if g == "Housing" else T.COOL_GREY
              for g in snap["group"]]

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=snap["annual_pct"], y=snap["group"], orientation="h",
        marker_color=colors,
        # Value labels outside each bar — no need for an x-axis grid hunt.
        text=[f"{v:+.1f}%" for v in snap["annual_pct"]],
        textposition="outside",
        textfont=dict(size=11, color=T.CHARCOAL),
        hovertemplate="<b>%{y}</b><br>%{x:.1f}%<extra></extra>",
    ))

    # Vertical line at RBA midpoint: visually splits "above target" from below.
    fig.add_vline(x=T.RBA_MIDPOINT,
                  line=dict(color=T.DEEP_TEAL, width=1, dash="dash"))

    layout = dict(T.PLOTLY_LAYOUT)
    layout["xaxis"] = dict(layout["xaxis"], title="Annual % change",
                            ticksuffix="%", showgrid=True,
                            gridcolor="#E5E7EB")
    layout["yaxis"] = dict(layout["yaxis"], title=None, showgrid=False)
    layout["height"] = 420
    layout["showlegend"] = False
    # Extra left margin so long group names ("Furnishings & Household") fit.
    layout["margin"] = dict(l=160, r=60, t=40, b=40)
    fig.update_layout(**layout)
    return fig


def v4_pressure_heatmap(df):
    """
    V4 — City × group heatmap of latest annual % change.

    Cells are double-sorted by row mean and column mean so the hottest
    city and hottest group end up in the top-left corner. Diverging
    colourscale is anchored at the RBA midpoint (zmid=2.5) so colour
    encodes "distance from target", not raw magnitude.
    """
    latest_date = df["date"].max()
    snap = df[(df["date"] == latest_date)
              & (df["city"].isin(dl.CITIES))
              & (df["group"].isin(dl.TOP_LEVEL_GROUPS))].copy()

    pivot = snap.pivot_table(
        index="city", columns="group", values="annual_pct", aggfunc="mean",
    )
    # Sort cities (rows) by mean pressure across groups, descending.
    pivot = pivot.loc[pivot.mean(axis=1).sort_values(ascending=False).index]
    # Sort groups (columns) by mean pressure across cities, descending.
    pivot = pivot[pivot.mean(axis=0).sort_values(ascending=False).index]

    fig = go.Figure(go.Heatmap(
        z=pivot.values,
        x=pivot.columns.tolist(),
        y=pivot.index.tolist(),
        colorscale=T.HEATMAP_DIVERGING,
        # zmid anchors the neutral colour at the policy target.
        # zmin/zmax are fixed so colour intensity is comparable over time.
        zmid=T.RBA_MIDPOINT, zmin=-2, zmax=10,
        text=[[f"{v:+.1f}" if pd.notna(v) else "" for v in row]
              for row in pivot.values],
        texttemplate="%{text}",
        textfont=dict(size=11, color=T.CHARCOAL),
        hovertemplate="<b>%{y}</b> · <b>%{x}</b><br>"
                      "Annual change: %{z:.1f}%<extra></extra>",
        colorbar=dict(title="% YoY", thickness=12,
                      tickfont=dict(size=10, color=T.MID_GREY),
                      ticksuffix="%"),
        xgap=2, ygap=2,    # 2-px gaps make individual cells legible
    ))

    layout = dict(T.PLOTLY_LAYOUT)
    # Column labels go up top (table-style), tilted to fit.
    layout["xaxis"] = dict(layout["xaxis"], title=None, side="top",
                            tickangle=-30)
    # Reverse y so the "hottest" city (top of pivot) sits at the top visually.
    layout["yaxis"] = dict(layout["yaxis"], title=None, autorange="reversed")
    layout["height"] = 460
    layout["margin"] = dict(l=80, r=40, t=80, b=40)
    fig.update_layout(**layout)
    return fig


def sparkline(df_annual, group, city="Australia"):
    """
    Modal drill-in — 12-month YoY trend for a single group × city.

    Triggered from V3 when the user clicks "Show 12-month trend".
    Deliberately minimalist: small height, tight margins, no legend.
    """
    d = df_annual.copy()
    if city == "Australia":
        # Same proxy as V3: mean across the 8 capitals.
        d = (d[d["city"].isin(dl.CITIES)]
             .groupby(["date", "group"], as_index=False)["annual_pct"].mean())
    else:
        d = d[d["city"] == city]
    d = d[d["group"] == group].sort_values("date").tail(12)

    fig = go.Figure(go.Scatter(
        x=d["date"], y=d["annual_pct"], mode="lines+markers",
        line=dict(color=T.VERMILLION, width=2.5),
        marker=dict(size=5),
        hovertemplate="%{x|%b %Y}<br>%{y:.1f}%<extra></extra>",
    ))
    fig.add_hline(y=T.RBA_MIDPOINT,
                  line=dict(color=T.DEEP_TEAL, width=1, dash="dash"))
    # Custom (not theme) layout — sparklines need a tighter footprint.
    fig.update_layout(
        height=180, margin=dict(l=20, r=20, t=20, b=20),
        paper_bgcolor=T.OFF_WHITE, plot_bgcolor=T.OFF_WHITE,
        xaxis=dict(showgrid=False, tickfont=dict(size=9, color=T.MID_GREY)),
        yaxis=dict(showgrid=True, gridcolor="#E5E7EB", ticksuffix="%",
                   tickfont=dict(size=9, color=T.MID_GREY)),
        showlegend=False,
        title=dict(text=f"<b>{group}</b> · {city} — last 12 months",
                   font=dict(size=12, color=T.CHARCOAL), x=0),
    )
    return fig


def whatif_real_wage_gap(df_annual, wage_growth_pct):
    """
    What-if scenario — per-capital bar of (hypothetical wage − city CPI).

    Bars are coloured by sign so the user can see at a glance which
    cities would still be losing ground at the chosen wage growth rate:
        positive (teal)      → real wage gain in that city
        negative (vermillion)→ wages still fall behind inflation

    Parameters
    ----------
    df_annual : DataFrame from dl.load_cpi_annual_pct().
    wage_growth_pct : float
        The user's sidebar choice, in percentage points.
    """
    latest_date = df_annual["date"].max()
    # Use the All-Groups CPI per city — the headline rate households feel.
    snap = df_annual[(df_annual["date"] == latest_date)
                     & (df_annual["group"] == "All Groups CPI")
                     & (df_annual["city"].isin(dl.CITIES))].copy()
    snap["gap"] = wage_growth_pct - snap["annual_pct"]
    # Sort ascending so the worst-off city sits at the bottom of the chart.
    snap = snap.sort_values("gap", ascending=True)

    colors = [T.DEEP_TEAL if g >= 0 else T.VERMILLION for g in snap["gap"]]
    fig = go.Figure(go.Bar(
        x=snap["gap"], y=snap["city"], orientation="h",
        marker_color=colors,
        text=[f"{g:+.1f} pp" for g in snap["gap"]],
        textposition="outside",
        textfont=dict(size=11, color=T.CHARCOAL),
        hovertemplate="<b>%{y}</b><br>Gap: %{x:+.2f} pp<extra></extra>",
    ))
    # Zero line = the break-even between losing and gaining real income.
    fig.add_vline(x=0, line=dict(color=T.COOL_GREY, width=1, dash="dash"))

    layout = dict(T.PLOTLY_LAYOUT)
    layout["xaxis"] = dict(layout["xaxis"],
                            title="Wage − CPI (percentage points)",
                            ticksuffix=" pp")
    layout["yaxis"] = dict(layout["yaxis"], title=None)
    layout["height"] = 360
    layout["showlegend"] = False
    layout["margin"] = dict(l=100, r=60, t=40, b=40)
    fig.update_layout(**layout)
    return fig
