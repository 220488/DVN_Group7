# DVN Group 7 — How Cost-of-Living Pressure Differs Across Australia

An interactive data visualisation dashboard exploring Australia's Consumer Price Index (CPI) trends across expenditure groups and capital cities (2024–2026).

Built for **36104 Data Visualisation** — Assignment 3, UTS.

---

## Project Overview

This project — _"How Cost-of-Living Pressure Differs Across Australia"_ — uses ABS Cost Price Index (CPI) and Wage Price Index (WPI) data to help **Cost-of-Living Policymakers** identify where affordability pressure is strongest, why it differs across the country, and where more targeted responses are needed.

> *"The cost of living is rising across Australia — but the pressure is not felt equally."*

**What the dashboard reveals:**

- **Inflation trends** — how inflation changes over time
- **City differences** — which cities are under greater pressure
- **Household costs** — which costs drive the most strain
- **Wage context** — whether wages are keeping pace with inflation

**Narrative arc (What → So What → What Next):**

- **What** — Inflation remains elevated across Australia.
- **So what** — Affordability pressure is not experienced equally across cities and household categories.
- **What next** — Policy responses should focus on where inflation pressure is most concentrated.

**Key questions explored:**

- Are wages keeping pace with inflation across Australia? (CPI vs WPI)
- Which expenditure groups are driving inflation?
- How do price pressures differ across capital cities?
- Where is affordability pressure most concentrated?

---

## Repository Structure

```
DVN_Group7_Library/
├── README.md                  # Project overview, setup, credits
├── docs/
│   ├── DATA_DICTIONARY.md     # Variable definitions, types, and provenance
│   └── DESIGN_SYSTEM.md       # Palette, typography, Tableau formatting rules
├── data/                      # Cleaned CSV files (derived from ABS releases)
├── src/                       # Application source code
│   ├── data_processing_and_analysis/   # Exploratory analysis notebooks (CPI + WPI)
│   └── dashboard/                      # Streamlit dashboard
│       ├── app.py                      # Main entry point
│       ├── components/                 # data_loader.py, theme.py, visuals.py
│       └── Preferences.tps             # Tableau custom colour palettes (install per design system)
└── .gitignore
```

---

## Dataset

| Field                | Detail                                                                                                              |
| -------------------- | ------------------------------------------------------------------------------------------------------------------- |
| **Source**           | Australian Bureau of Statistics (ABS)                                                                               |
| **Publication**      | Consumer Price Index, Australia                                                                                     |
| **Catalogue No.**    | 6401.0                                                                                                              |
| **Reference period** | June 2024 – February 2026 (monthly); quarterly historical                                                           |
| **Index reference**  | September 2025 = 100.0                                                                                              |
| **Geographic scope** | Weighted average of 8 capital cities (Sydney, Melbourne, Brisbane, Adelaide, Perth, Hobart, Darwin, Canberra)       |
| **Licence**          | [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/)          |
| **URL**              | https://www.abs.gov.au/statistics/economy/price-indexes-and-inflation/consumer-price-index-australia/latest-release |

For full variable definitions, data types, units, and transformation notes, see [docs/DATA_DICTIONARY.md](docs/DATA_DICTIONARY.md).

---

## Design System

All visual decisions for the dashboard — colour palettes, typography, Tableau formatting rules, chart-specific guidelines, and accessibility standards — are defined in [docs/DESIGN_SYSTEM.md](docs/DESIGN_SYSTEM.md). The companion file [src/dashboard/Preferences.tps](src/dashboard/Preferences.tps) provides the custom Tableau colour palettes referenced in that document; install instructions are in §4.1.

Use the design system as the single source of truth before authoring or modifying any visual.

---

## Credits

### Team — Group 7

| Name                | Role                    | Responsibilities                                                            |
| ------------------- | ----------------------- | --------------------------------------------------------------------------- |
| Ying-Kai Liao (Kai) | Project Manager         | Sprint planning, Gantt, syncs, pitch coordination                           |
| Desmond Kar Hou Lee | Data Analyst            | Dataset inspection, cleaning, wage join, headline findings, data validation |
| Jacky               | Visual Designer         | Palette, typography, wireframes, design system, accessibility audit         |
| Kripa               | Narrative Lead          | Policymaker persona, narrative arc, tooltip copy, presenter coaching        |
| Dhrishita           | Dashboard Developer     | Tool setup, dashboard build, advanced features, deployment                  |
| Shreeya             | Deck & Pitch Lead       | Slide deck, pitch structure, dry runs, rehearsal                            |
| Indigo Yufan Gong   | Technical Documentarian | GitHub scaffolding, README, Data Dictionary, Credits, video submission      |

### Data Attribution

Australian Bureau of Statistics. (2026). _Consumer Price Index, Australia, February 2026_ (Cat. No. 6401.0). ABS. https://www.abs.gov.au/statistics/economy/price-indexes-and-inflation/consumer-price-index-australia/latest-release

Licensed under [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/).

---
