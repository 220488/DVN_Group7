# components/data_loader.py
"""
ABS data loader — turns wide xlsx files into tidy DataFrames.

The ABS publishes CPI and WPI as multi-sheet Excel workbooks with a
9-row metadata block above the data. Every loader in this module
follows the same three-step recipe:

    1.  _clean_abs_sheet  — read the workbook, promote row 0 to headers,
                            strip the metadata rows, coerce dtypes.
    2.  _wide_to_tidy     — melt the wide series-columns to a tidy
                            (date, measure, item, geography, value) frame.
    3.  filter + rename   — keep only the rows the dashboard needs and
                            give them domain-friendly names.

Every public loader is wrapped in @st.cache_data so re-runs of the
Streamlit script (which happen on every widget interaction) re-use the
parsed DataFrame instead of re-reading Excel each time.
"""
from pathlib import Path
import pandas as pd
import streamlit as st

# Resolve the data directory relative to this file so the app works
# regardless of the working directory Streamlit is launched from.
DATA_DIR = Path(__file__).resolve().parent.parent / "data"

# The 8 Australian capital cities the dashboard reports on.
# "Australia" (the national series) is handled separately when needed.
CITIES = ["Sydney", "Melbourne", "Brisbane", "Adelaide",
          "Perth", "Hobart", "Darwin", "Canberra"]

# Map verbose ABS group names → shorter labels for chart axes.
# Keys must match the ABS strings exactly (case-sensitive).
GROUP_DISPLAY = {
    "All groups CPI":                                 "All Groups CPI",
    "Food and non-alcoholic beverages":               "Food & Beverages",
    "Alcohol and tobacco":                            "Alcohol & Tobacco",
    "Clothing and footwear":                          "Clothing & Footwear",
    "Housing":                                        "Housing",
    "Furnishings, household equipment and services": "Furnishings & Household",
    "Health":                                         "Health",
    "Transport":                                      "Transport",
    "Communication":                                  "Communication",
    "Recreation and culture":                         "Recreation & Culture",
    "Education":                                      "Education",
    "Insurance and financial services":               "Insurance & Finance",
}
# All groups EXCEPT the "All Groups CPI" aggregate — used wherever we
# rank or compare expenditure categories against each other.
TOP_LEVEL_GROUPS = [g for g in GROUP_DISPLAY.values() if g != "All Groups CPI"]


def _clean_abs_sheet(filepath, sheet="Data1"):
    """
    Read one ABS sheet and return a date-indexed wide DataFrame.

    ABS workbook layout:
        row 0       → series identifiers (become column names)
        rows 1–9    → metadata (units, frequency, series ID, etc.)
        row 10+     → the actual observations

    Series identifiers can repeat across sheets (e.g. Data1 + Data2 of
    CPI_CapitalCities_11 both have an 'Index Numbers ; Housing ; …'),
    so we de-duplicate them before assigning as the column index.
    """
    raw = pd.read_excel(filepath, sheet_name=sheet, header=None)
    col_names = raw.iloc[0].tolist()

    # De-dup repeated column names by suffixing '__dup2', '__dup3', …
    # (pandas would silently overwrite same-named columns otherwise).
    seen, deduped = {}, []
    for c in col_names:
        key = str(c)
        seen[key] = seen.get(key, 0) + 1
        deduped.append(c if seen[key] == 1 else f"{c}__dup{seen[key]}")
    deduped[0] = "date"  # the first column is always the period

    df = raw.iloc[10:].copy()         # drop the 9-row metadata block
    df.columns = deduped
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df = df.dropna(subset=["date"]).set_index("date")

    # Force every value column numeric (Excel sometimes ships strings).
    for c in df.columns:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    return df


def _parse_series_string(s):
    """
    Split an ABS series identifier into its three meaningful parts.

    Example:
        "Index Numbers ;  Housing ;  Sydney ;"
            → ("Index Numbers", "Housing", "Sydney")

    Returns (measure, item, geography). Trailing or missing parts
    fall back to empty strings so callers can rely on a fixed arity.
    """
    s = str(s)
    if "__dup" in s:                  # strip our de-dup suffix first
        s = s.split("__dup")[0]
    parts = [p.strip() for p in s.split(";") if p.strip()]
    if len(parts) >= 3:
        return parts[0], parts[1], parts[2]
    if len(parts) == 2:
        return parts[0], parts[1], ""
    return s, "", ""


def _wide_to_tidy(wide, value_name):
    """
    Melt one wide ABS sheet into a long/tidy frame.

    Output columns: date, <value_name>, measure, item, geography.
    Rows with NaN values are dropped per-column so each series only
    contributes the periods where it actually has data.
    """
    rows = []
    for col in wide.columns:
        measure, item, geo = _parse_series_string(col)
        sub = wide[col].dropna().reset_index()
        sub.columns = ["date", value_name]
        sub["measure"] = measure
        sub["item"] = item
        sub["geography"] = geo
        rows.append(sub)
    return pd.concat(rows, ignore_index=True) if rows else pd.DataFrame()


# ──────────────────────────────────────────────────────────────────────────────
# Public loaders — each returns the minimal columns needed by the dashboard
# ──────────────────────────────────────────────────────────────────────────────

@st.cache_data(show_spinner=False)
def load_cpi_monthly():
    """
    Monthly CPI index by capital city (All Groups CPI only).

    Used by V2 (city comparison) to compute rolling 12-month YoY changes.
    Returned columns: date, city, cpi_index.
    """
    wide = _clean_abs_sheet(DATA_DIR / "CPI_CapitalCities_09.xlsx")
    tidy = _wide_to_tidy(wide, "value")
    # Keep "Index Numbers" rows only (ABS also ships % change rows here).
    tidy = tidy[tidy["measure"].str.contains("Index Numbers", na=False)].copy()
    # V2 needs city-level overall CPI, not sub-groups.
    tidy = tidy[tidy["item"].str.strip() == "All groups CPI"].copy()
    tidy = tidy[tidy["geography"].isin(CITIES)].copy()
    tidy = tidy.rename(columns={"value": "cpi_index", "geography": "city"})
    return tidy[["date", "city", "cpi_index"]]


@st.cache_data(show_spinner=False)
def load_cpi_quarterly():
    """
    Quarterly CPI index with long history (1948 →) and pre-computed YoY.

    YoY is calculated as a 4-quarter percent change within each city,
    so callers can plot it directly without further wrangling.
    Returned columns: date, city, cpi_index, cpi_yoy.
    """
    wide = _clean_abs_sheet(DATA_DIR / "CPI_Quarterly_01.xlsx")
    tidy = _wide_to_tidy(wide, "value")
    tidy = tidy[tidy["measure"].str.contains("Index Numbers", na=False)].copy()
    # ABS leaves the national series with an empty geography string.
    tidy["geography"] = tidy["geography"].replace({"": "Australia"})
    tidy = tidy.rename(columns={"value": "cpi_index", "geography": "city"})
    tidy = tidy.sort_values(["city", "date"])
    tidy["cpi_yoy"] = tidy.groupby("city")["cpi_index"].pct_change(4) * 100
    return tidy[["date", "city", "cpi_index", "cpi_yoy"]]


@st.cache_data(show_spinner=False)
def load_cpi_annual_pct():
    """
    Annual % change by expenditure group × city, across all sub-sheets.

    The ABS Table 11 workbook splits its series across Data1–Data5 sheets;
    we union them, then keep only the "Percentage Change" rows.
    Returned columns: date, city, group, annual_pct.
    """
    parts = []
    for sheet in ["Data1", "Data2", "Data3", "Data4", "Data5"]:
        try:
            wide = _clean_abs_sheet(DATA_DIR / "CPI_CapitalCities_11.xlsx", sheet=sheet)
            parts.append(_wide_to_tidy(wide, "value"))
        except Exception:
            # Some workbooks may not have every sheet — skip silently.
            continue
    tidy = pd.concat(parts, ignore_index=True)
    tidy = tidy[tidy["measure"].str.contains("Percentage Change", na=False)].copy()
    tidy = tidy[tidy["geography"].isin(CITIES + ["Australia"])].copy()
    # Map ABS group → display label; drop rows for groups we don't show.
    tidy["group"] = tidy["item"].map(GROUP_DISPLAY)
    tidy = tidy.dropna(subset=["group", "value"])
    tidy = tidy.rename(columns={"value": "annual_pct", "geography": "city"})
    # Defensive: collapse any duplicate (date, city, group) rows by mean.
    tidy = (tidy.groupby(["date", "city", "group"], as_index=False)["annual_pct"]
                .mean())
    return tidy[["date", "city", "group", "annual_pct"]]


@st.cache_data(show_spinner=False)
def load_wpi_quarterly():
    """
    National quarterly Wage Price Index — total hourly rates.

    Returned columns: date, wpi_index, wpi_yoy (4-quarter pct change).
    """
    wide = _clean_abs_sheet(DATA_DIR / "WPI_Table1.xlsx")
    tidy = _wide_to_tidy(wide, "value")
    # Keep the headline series only: quarterly index of total hourly rates.
    mask = (
        tidy["measure"].str.contains("Quarterly Index", na=False)
        & tidy["item"].str.contains("Total hourly rates", na=False)
    )
    tidy = tidy[mask].copy()
    tidy = tidy.rename(columns={"value": "wpi_index"})
    tidy = tidy[tidy["geography"] == "Australia"].copy()
    # Multiple ABS series can share a date (different industries); take one.
    tidy = tidy.sort_values("date").drop_duplicates(subset=["date"])
    tidy["wpi_yoy"] = tidy["wpi_index"].pct_change(4) * 100
    return tidy[["date", "wpi_index", "wpi_yoy"]]


@st.cache_data(show_spinner=False)
def cpi_vs_wpi_joined():
    """
    Inner-join national CPI (quarterly) with national WPI (quarterly).

    The result drives V1 — the headline "are wages keeping pace?" chart.
    Returned columns: date, cpi_yoy, wpi_yoy.
    """
    cpi = load_cpi_quarterly()
    cpi_au = cpi[cpi["city"] == "Australia"][["date", "cpi_yoy"]]
    wpi = load_wpi_quarterly()[["date", "wpi_yoy"]]
    df = pd.merge(cpi_au, wpi, on="date", how="inner")
    return df.dropna().sort_values("date")
