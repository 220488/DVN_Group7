# src/

Application source code for the Group 7 cost-of-living dashboard.

## Folder Purpose

| Path | Purpose |
|---|---|
| `data_processing_and_analysis/` | Exploratory analysis notebooks (e.g. `CPI_vs_WPI_insights_analysis.ipynb`) — CPI trends, expenditure groups, city comparison, CPI vs WPI real-wage gap |
| `dashboard/` | Streamlit dashboard (`app.py` + `components/`) and the Tableau `Preferences.tps` colour palette file |
| `dashboard/app.py` | Streamlit entry point — main dashboard application |
| `dashboard/components/` | Internal modules: `data_loader.py`, `theme.py`, `visuals.py` |
| `dashboard/Preferences.tps` | Tableau custom colour palettes — install per `docs/DESIGN_SYSTEM.md` §4.1 |

## Who works here

**Dhrishita** — Dashboard Developer: `dashboard/app.py`, `dashboard/components/`
**Desmond Kar Hou Lee** — Data Analyst: `data_processing_and_analysis/` (notebooks that derive insights from cleaned ABS CSVs in `../data/`)
