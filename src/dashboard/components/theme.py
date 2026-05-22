# components/theme.py
"""
Design system tokens — colours and Plotly defaults.

Centralising every colour, layout default, and reference constant here means:
  • the four visuals in visuals.py stay visually consistent,
  • a palette change is a one-line edit, not a hunt-and-replace,
  • app.py can reuse the same NAVY/GREY tones in its CSS so the Streamlit
    chrome and the Plotly charts read as one coherent product.
"""

# ──────────────────────────────────────────────────────────────────────────────
# Core palette — neutral framing for the dashboard chrome
# ──────────────────────────────────────────────────────────────────────────────
NAVY            = "#1B3A5C"   # primary brand colour: headings, KPI numbers
SLATE_BLUE      = "#3D6B99"   # secondary; used for the WPI (wages) line
OFF_WHITE       = "#FAFBFC"   # chart backgrounds (paper + plot area)
LIGHT_GREY      = "#F0F2F5"   # sidebar background
CHARCOAL        = "#1A1A2E"   # body text, axis labels at full strength
MID_GREY        = "#6B7280"   # secondary text, axis tick labels
PALE_GREY       = "#D1D5DB"   # borders, axis lines

# ──────────────────────────────────────────────────────────────────────────────
# Semantic colours — meaning baked into the hue
# ──────────────────────────────────────────────────────────────────────────────
VERMILLION      = "#D64045"   # inflation / housing / pressure (always "bad up")
DEEP_TEAL       = "#1A8A6E"   # easing / wage gains / RBA target band
AMBER           = "#E8910C"   # reserved for future emphasis (currently unused)
COOL_GREY       = "#9CA3AF"   # de-emphasised bars / zero-reference lines

# CPI vs WPI pair — fixed so the two lines mean the same thing every chart
CPI_COLOR = VERMILLION
WPI_COLOR = SLATE_BLUE

# ──────────────────────────────────────────────────────────────────────────────
# 8 capital cities — colourblind-safe Dark2 palette (ColorBrewer)
# Order does not encode meaning; the same colour always maps to the same city.
# ──────────────────────────────────────────────────────────────────────────────
CITY_COLORS = {
    "Sydney":    "#1B9E77",
    "Melbourne": "#D95F02",
    "Brisbane":  "#7570B3",
    "Adelaide":  "#E7298A",
    "Perth":     "#66A61E",
    "Hobart":    "#E6AB02",
    "Darwin":    "#A6761D",
    "Canberra":  "#666666",
}

# 7-stop diverging scale for V4 heatmap.
# Anchored at the RBA midpoint (2.5%): teal = below target, vermillion = above.
# The middle stop is OFF_WHITE so the chart "fades to background" at target.
HEATMAP_DIVERGING = [
    [0.00, "#1A8A6E"],
    [0.17, "#7EC4AA"],
    [0.33, "#C5E5D6"],
    [0.50, "#FAFBFC"],
    [0.67, "#F0A8AA"],
    [0.83, "#E06E72"],
    [1.00, VERMILLION],
]

# ──────────────────────────────────────────────────────────────────────────────
# Plotly layout defaults — every figure spreads this dict then overrides fields
# ──────────────────────────────────────────────────────────────────────────────
PLOTLY_LAYOUT = dict(
    font=dict(family="-apple-system, BlinkMacSystemFont, sans-serif",
              size=12, color=CHARCOAL),
    paper_bgcolor=OFF_WHITE,
    plot_bgcolor=OFF_WHITE,
    margin=dict(l=40, r=20, t=50, b=40),
    # x-axis: no gridlines (time axis reads cleanest without them)
    xaxis=dict(showgrid=False, linecolor=PALE_GREY, tickcolor=PALE_GREY,
               title_font=dict(size=11, color=MID_GREY),
               tickfont=dict(size=10, color=MID_GREY)),
    # y-axis: faint horizontal gridlines aid value reading
    yaxis=dict(gridcolor="#E5E7EB", linecolor=PALE_GREY, tickcolor=PALE_GREY,
               title_font=dict(size=11, color=MID_GREY),
               tickfont=dict(size=10, color=MID_GREY)),
    # Legend floats above the plot area, right-aligned
    legend=dict(font=dict(size=10, color=CHARCOAL),
                bgcolor="rgba(0,0,0,0)", orientation="h",
                yanchor="bottom", y=1.02, xanchor="right", x=1),
)

# ──────────────────────────────────────────────────────────────────────────────
# RBA inflation target — the reference line every CPI chart should respect
# ──────────────────────────────────────────────────────────────────────────────
RBA_TARGET_LOW  = 2.0    # bottom of the 2–3% target band
RBA_TARGET_HIGH = 3.0    # top of the band
RBA_MIDPOINT    = 2.5    # used as zmid in the heatmap and reference vline/hline

# Footer attribution shown beneath the last visual in app.py
SOURCE_ATTRIBUTION = (
    "Source: ABS Consumer Price Index (Cat. No. 6401.0); "
    "ABS Wage Price Index (Cat. No. 6345.0). Latest: Feb 2026."
)
