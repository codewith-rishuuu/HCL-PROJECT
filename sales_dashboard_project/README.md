# Sales Performance Dashboard (Python + Oracle SQL + Power BI)

HCL training project, Data Analytics track, Project No. 1 from the ABES 2nd-year project list. Retail and e-commerce domain.

## What it does
Cleans a messy retail sales file with pandas, loads it into an Oracle star schema, analyses it with SQL (joins, GROUP BY, window functions) and presents 6 KPIs, 3 slicers and drill-down in a dashboard.

## Folder map
| Path | Contents |
|---|---|
| `data/raw/` | Raw CSV with injected quality problems (20,220 rows) |
| `data/clean/` | Clean CSV, rejected rows, star-schema CSVs, `data_quality_log.json` |
| `python/` | `generate_raw_data.py`, `clean_data.py`, `verify_sql_sqlite.py`, `build_dashboard.py`, `make_er_diagram.py` |
| `sql/` | Oracle DDL, load guide, 9 analysis queries, 3 views, reconciliation checks |
| `dashboard/sales_dashboard.html` | Interactive dashboard (open in any browser) |
| `powerbi/` | Place your `.pbix` here (see `docs/PowerBI_build_guide.md`) |
| `docs/` | Report, ER diagram, KPI definitions, insights, test cases, demo script |

## Run it
```
cd python
python generate_raw_data.py     # optional, recreates the raw file
python clean_data.py            # raw -> clean + star schema + quality log
python verify_sql_sqlite.py     # runs the SQL and checks it against pandas
python build_dashboard.py       # rebuilds dashboard/sales_dashboard.html
```
Needs Python 3.9+ with pandas, numpy and matplotlib. Then in Oracle run `sql/01_create_tables.sql`, load the CSVs (`sql/02_load_data.md`), `03` to `05`.

## Headline results
Total sales INR 6.96 Cr, 19,900 orders, 13.4% growth in 2024, Electronics 28.4% of sales, festive peak in Oct-Nov. Details in `docs/Insights_Summary.md`.

## Honest notes
- The data is **synthetic** (generated with a fixed seed), because Kaggle was not reachable. To use a real Kaggle retail file, map its columns to the 13 raw column names and rerun.
- The SQL is ANSI/Oracle compatible and was executed and verified in SQLite, not in a live Oracle database. Run it in Oracle before submitting and note the output.
- The `.pbix` must be built in Power BI Desktop (it cannot be created outside it). The build guide has the model, DAX and layout.
