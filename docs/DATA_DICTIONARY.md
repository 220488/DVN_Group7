# Data Dictionary

**Project:** DVN Group 7 — How Cost-of-Living Pressure Differs Across Australia
**Maintained by:** Indigo Yufan Gong (Technical Documentarian)
**Last updated:** 2026-05-21

This document defines every variable used in the project — its **type**, **unit**, and **provenance** (which ABS publication, table, and series it comes from, or where it is derived in the notebook).

---

## 1. Sources

| Field | CPI | WPI |
|---|---|---|
| Publisher | Australian Bureau of Statistics (ABS) | Australian Bureau of Statistics (ABS) |
| Publication | Consumer Price Index, Australia | Wage Price Index, Australia |
| Catalogue number | 6401.0 | 6345.0 |
| Latest release in repo | February 2026 | December 2025 quarter |
| Coverage in this project | Apr 2024 – Mar 2026 (monthly); Sep 1948 – Mar 2026 (quarterly) | Sep 1997 – Dec 2025 (quarterly) |
| Index reference period | September 2025 = 100.0 | September quarter 2020 = 100.0 |
| Licence | CC BY 4.0 | CC BY 4.0 |
| URL | https://www.abs.gov.au/statistics/economy/price-indexes-and-inflation/consumer-price-index-australia/latest-release | https://www.abs.gov.au/statistics/economy/price-indexes-and-inflation/wage-price-index-australia/latest-release |

---

## 2. Provenance

The project uses 8 ABS time-series workbooks, stored as CSV folders under [data/](../data/). These are the **canonical source** for analysis.

Each `_csv/` folder contains:

- `Data1-Table 1.csv` — the time-series data (period × series matrix). CPI Table 11 is split across **`Data1` to `Data5`** (load and concatenate).
- `Index-Table 1.csv` — series metadata (one row per series — see §3 for fields).
- `Enquiries-Table 1.csv` — ABS contact info (ignore).

### 2.1 CPI files (ABS Cat. 6401.0)

| Source folder | ABS table | Title | Frequency | Geography |
|---|---|---|---|---|
| `data/CPI_Table1_csv/` | Table 1 | CPI: All Groups, Index numbers and Percentage change | Monthly | 8 capital cities + Australia |
| `data/CPI_Table6_csv/` | Table 6 | CPI: Analytical Series, Weighted Average of Eight Capital Cities | Monthly | Australia (weighted 8-city average) |
| `data/CPI_Table9_csv/` | Table 9 | CPI: Groups, Index Numbers by Capital City | Monthly | 8 capital cities × 11 groups |
| `data/CPI_Table11_csv/` | Table 11 | CPI: Group, Sub-group and Expenditure Class, Annual percentage change, by Capital City | Monthly | 8 capital cities × ~90 sub-items |
| `data/cpi_table17_csv/` | Table 17 | CPI: Quarterly All Groups, Index numbers and Percentage change | Quarterly | 8 capital cities + Australia |

### 2.2 WPI files (ABS Cat. 6345.0)

| Source folder | ABS table | Title | Frequency | Geography |
|---|---|---|---|---|
| `data/WPI_Table1_csv/` | Table 1 | Total Hourly Rates of Pay Excluding Bonuses: Sector, Original, Seasonally Adjusted and Trend | Quarterly | Australia × {Private, Public, Combined} |
| `data/WPI_Table2b_csv/` | Table 2b | Total Hourly Rates of Pay Excluding Bonuses: All Sectors by State, Original | Quarterly | 8 states/territories |
| `data/WPI_Table5b_csv/` | Table 5b | Total Hourly Rates of Pay Excluding Bonuses: Sector by Industry, Original | Quarterly | Australia × 19 ANZSIC industries × {Private, Public} |

### 2.3 Raw ABS xlsx archives

Earlier downloads of the same CPI release are also kept under `data/CPI-Australia/`, `data/CPI-Capital-cities/`, and `data/CPI-Quarterly/` (xlsx). These are retained for verification only.

---

## 3. ABS series schema

Every column in an ABS `Data1` sheet corresponds to a single time series, identified by one row of the `Index` sheet. The metadata fields are:

| Field | Type | Description | Example |
|---|---|---|---|
| `Data Item Description` | string | Semicolon-separated label: *measure ; group/item ; geography (; sector)* | `Index Numbers ; All groups CPI ; Sydney ;` |
| `Series Type` | string | One of: `Original`, `Seasonally Adjusted`, `Trend` | `Original` |
| `Series ID` | string | Unique ABS identifier — **primary key** for joining | `A130393720C` |
| `Series Start` / `Series End` | date | Date range covered by the series | `Apr-2024` / `Mar-2026` |
| `No. Obs.` | integer | Observation count | `24` |
| `Unit` | string | `Index Numbers` or `Percent` | `Index Numbers` |
| `Data Type` | string | `INDEX` (level) or `PERCENT` (change) | `INDEX` |
| `Freq.` | string | `Month` or `Quarter` | `Month` |
| `Collection Month` | integer | Reference month within the period | `1` |

**Period axis** — first column of the `Data1` sheet, holds the reference period as an Excel date. Loaded as a `datetime` index in the notebook.

---

## 4. Variables used in this project

### 4.1 CPI — index level and headline change

| Variable (logical) | Type | Unit | ABS Source | Provenance notes |
|---|---|---|---|---|
| `cpi_index` | float | Index points (Sep 2025 = 100) | Table 1 / Table 9 / Table 17 | `Data Type = INDEX`, `Series Type = Original` |
| `cpi_annual_pct` | float | Percentage (%) | Table 1 (monthly), Table 17 (quarterly) | Measure: `Percentage Change from Corresponding Month of Previous Year` |
| `cpi_quarterly_pct` | float | Percentage (%) | Table 17 | Measure: `Percentage Change from Previous Period` |
| `expenditure_group` | string (categorical) | — | Table 9 / Table 11 row dimension | One of 11 ABS groups (see §6) |
| `city` | string (categorical) | — | Tables 1, 9, 11, 17 | One of 8 capital cities or `Australia` (see §7) |

### 4.2 CPI — analytical series (Table 6 only)

These are Seasonally Adjusted series the RBA uses to measure underlying inflation.

| Variable | Type | Unit | ABS Series example | Description |
|---|---|---|---|---|
| `headline_cpi_pct` | float | % | `A130404536F` | All-groups CPI YoY change |
| `trimmed_mean_pct` | float | % | `A130400382R` | YoY change after removing top/bottom 15% by weight |
| `weighted_median_pct` | float | % | `A130400613L` | YoY change at the midpoint of the weight distribution |
| `tradables_pct` | float | % | (Tradables YoY) | Items exposed to international competition |
| `non_tradables_pct` | float | % | (Non-tradables YoY) | Domestic items |
| `discretionary_pct` | float | % | (Discretionary YoY) | Non-essential spending |
| `non_discretionary_pct` | float | % | (Non-Discretionary YoY) | Essential spending |
| `goods_pct` / `services_pct` | float | % | (Market goods / services YoY) | Physical goods vs services split |

### 4.3 WPI — wage index and change

| Variable | Type | Unit | ABS Source | Provenance notes |
|---|---|---|---|---|
| `wpi_index` | float | Index points (Sep 2020 = 100) | WPI Tables 1, 2b, 5b | `Quarterly Index ; Total hourly rates of pay excluding bonuses ; …` |
| `wpi_quarterly_pct` | float | % | WPI Tables 1, 2b, 5b | Measure: `Percentage Change from Previous Quarter` |
| `wpi_annual_pct` | float | % | WPI Tables 1, 2b, 5b | Measure: `Percentage Change from Corresponding Quarter of Previous Year` |
| `sector` | string (categorical) | — | WPI Table 1 | `Private`, `Public`, or `Private and Public` |
| `state` | string (categorical) | — | WPI Table 2b | NSW, VIC, QLD, SA, WA, TAS, NT, ACT |
| `industry` | string (categorical) | — | WPI Table 5b | One of 19 ANZSIC industries (Mining, Manufacturing, Construction, Retail trade, …) |

---

## 5. Derived variables

Created during analysis in [`src/data_processing_and_analysis/CPI_vs_WPI_insights_analysis.ipynb`](../src/data_processing_and_analysis/CPI_vs_WPI_insights_analysis.ipynb). Not present in any ABS source file.

| Variable | Type | Created in | Source inputs | Description |
|---|---|---|---|---|
| `clean_t1` | DataFrame | `clean_abs_table()` | CPI_Table1.xlsx | Parsed Table 1 with datetime index, series-description column headers, numeric values. Shape: 24 rows × 27 cols |
| `clean_t6` | DataFrame | `clean_abs_table()` | CPI_Table6.xlsx | Parsed Table 6. Shape: 24 rows × 171 cols |
| `clean_t9` | DataFrame | `clean_abs_table()` | CPI_Table9.xlsx | Parsed Table 9. Shape: 24 rows × 96 cols |
| `clean_t11` | DataFrame | `clean_abs_table()` | CPI_Table11.xlsx (single sheet) | Parsed Table 11 Data1 sheet only — used as base before combining |
| `combined_t11` | DataFrame | Table 11 section | Data1–Data5 sheets of CPI_Table11.xlsx | Horizontal concatenation of all 5 Table 11 sheets. Shape: 91 rows × 1,056 cols. Full sub-category coverage across all 8 cities |
| `clean_w1` | DataFrame | `clean_abs_table()` | WPI_Table1.xlsx, filtered `["2024":]` | Parsed national WPI. Shape: 8 rows × 27 cols |
| `clean_w2b` | DataFrame | `clean_abs_table()` | WPI_Table2b.xlsx, filtered `["2024":]` | Parsed WPI by state. Shape: 8 rows × 27 cols |
| `clean_w5b` | DataFrame | `clean_abs_table()` | WPI_Table5b.xlsx, filtered `["2024":]` | Parsed WPI by industry. Shape: 8 rows × 132 cols |
| `combined` | DataFrame | Table 6 section | `clean_t6` | Two-column frame: Headline CPI YoY % vs Trimmed Mean YoY %. Used for rebate illusion analysis |
| `annual_aus` | Series | Table 1 section | `clean_t1`, col index [9] | National monthly CPI annual % change. Available Apr-2025 to Mar-2026 (12 obs) |
| `cat_df` | Series | Table 11 section | `combined_t11` | Average annual % change per expenditure group, averaged across all 8 cities at latest period (Mar-2026). Index = group label, values = float % |
| `sub_df` | Series | Sub-item section | `combined_t11` | Average annual % change per sub-item, averaged across cities with ≥2 observations at latest period. Sorted descending |
| `top10` | Series | Sub-item section | `sub_df` | Top 10 fastest-rising sub-items. Slice of `sub_df.head(10)` |
| `overall` | dict → Series | Table 11/city section | `combined_t11` | Overall annual CPI % change per city at latest period. Keys = city names, values = float % |
| `city_series` | Series | City section | `overall` | `pd.Series(overall).sort_values(ascending=False)` — used for bar chart |
| `heatmap_data` | dict of dicts | City section | `combined_t11` | Nested dict: city → {category → annual % change}. Used to build heatmap |
| `heat_df` | DataFrame | City section | `heatmap_data` | `pd.DataFrame(heatmap_data).T` — cities as rows, categories as columns |
| `wpi_private` | Series | WPI Table 1 section | `clean_w1`, `iloc[:, 21]` | Private sector WPI annual % change, Seasonally Adjusted. 8 quarterly obs |
| `wpi_public` | Series | WPI Table 1 section | `clean_w1`, `iloc[:, 22]` | Public sector WPI annual % change, Seasonally Adjusted. 8 quarterly obs |
| `wpi_combined` | Series | WPI Table 1 section | `clean_w1`, `iloc[:, 23]` | Combined (Private + Public) WPI annual % change, Seasonally Adjusted. **Primary WPI series used in gap analysis** |
| `industry_df` | Series | Industry section | `clean_w5b`, cols 113–130 | Latest (Dec-2025) annual % change per industry — Private and Public combined. Sorted descending |
| `state_df` | Series | State section | `clean_w2b`, cols 18–25 | Latest (Dec-2025) annual % change per state. Sorted ascending |
| `cpi_annual` (quarterly) | Series | Gap chart section | `cpi_table17.xlsx`, `iloc[:, 8]` | Quarterly CPI annual % change computed via `pct_change(4)` on Table 17 index numbers. Filtered to `"2024":"2025-12"` (8 obs). Standard ABS methodology |
| `gap_df` | DataFrame | Gap chart section | `cpi_annual` + `wpi_combined` | Inner join on quarterly date. Three columns: CPI (%), WPI (%), Real Wage Gap (WPI minus CPI, percentage points). 8 obs: Mar-2024 to Dec-2025 |
| `national_cpi` | float | Industry/State sections | Hardcoded | Single CPI benchmark used for industry/state snapshot comparisons. Set to `3.8` (monthly Dec-2025 CPI from Table 1). **Note:** Gap chart uses quarterly CPI (3.6%) — see [README §9 Methodology Notes](README.md#9-methodology-notes) for explanation |
| `INDUSTRIES_GRID` | dict | Industry loop section | — | Maps 18 industry labels to column index positions in `clean_w5b` (cols 113–130). Used for time-series loop and grid charts |
| `STATES_IDX` | dict | State gap section | — | Maps 8 state/territory labels to column index positions in `clean_w2b` (cols 18–25) |

---

## 6. Expenditure groups (11)

The ABS defines 11 expenditure groups that make up the headline CPI basket.

| Code | Group name | Description |
|---|---|---|
| `G01` | Food and non-alcoholic beverages | Groceries, fresh produce, restaurant meals |
| `G02` | Alcohol and tobacco | Alcoholic drinks, tobacco products |
| `G03` | Clothing and footwear | Garments, shoes, accessories |
| `G04` | Housing | Rent, new dwelling purchases, utilities (electricity, gas, water) |
| `G05` | Furnishings and household equipment | Furniture, appliances, household tools |
| `G06` | Health | Medical services, pharmaceuticals, hospital costs |
| `G07` | Transport | Automotive fuel, vehicle purchase, public transport fares |
| `G08` | Communication | Phone plans, internet services, postal |
| `G09` | Recreation and culture | Entertainment, travel, sport, arts |
| `G10` | Education | Tuition fees, childcare |
| `G11` | Insurance and financial services | Home/car/health insurance, bank fees |

---

## 7. Capital cities (8) and states (WPI)

| CPI city | Corresponding WPI state |
|---|---|
| Sydney | New South Wales (NSW) |
| Melbourne | Victoria (VIC) |
| Brisbane | Queensland (QLD) |
| Adelaide | South Australia (SA) |
| Perth | Western Australia (WA) |
| Hobart | Tasmania (TAS) |
| Darwin | Northern Territory (NT) |
| Canberra | Australian Capital Territory (ACT) |

Headline national figures use the label `Australia` (weighted average of the 8 capital cities).

---

## 8. Citations

> Australian Bureau of Statistics. (2026). *Consumer Price Index, Australia, February 2026* (Cat. No. 6401.0). Commonwealth of Australia. https://www.abs.gov.au/statistics/economy/price-indexes-and-inflation/consumer-price-index-australia/latest-release

> Australian Bureau of Statistics. (2026). *Wage Price Index, Australia, December 2025 quarter* (Cat. No. 6345.0). Commonwealth of Australia. https://www.abs.gov.au/statistics/economy/price-indexes-and-inflation/wage-price-index-australia/latest-release

Both publications are licensed under [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/).
