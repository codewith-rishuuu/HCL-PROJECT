# Test cases and acceptance evidence

## Key test cases (from the project list)
| Test case | Injected into raw data | How handled | Result |
|---|---|---|---|
| Null rows | 150 missing Customer_ID, 120 missing Region, 80 missing Sales | ID set to `C_UNKNOWN`; Region derived from City; Sales recomputed as price x qty x (1-discount) | 0 nulls remain (asserted in `clean_data.py`) |
| Duplicate rows | 220 exact duplicates | Dropped, first kept | 220 removed, `Order_ID` unique |
| Negative amounts | 120 negative Sales | Sign error corrected by recompute | 0 negative sales remain; SQL check `negative sales = 0` |
| Date format errors | 250 `DD/MM/YYYY` dates, 40 impossible (`31/02/2023`) | ISO parsed first, then DD/MM/YYYY; impossible dates rejected | 249 converted, 40 rejected to `retail_sales_rejected.csv` |
| Region slicer | Case and spacing variants (`north`, ` West `) | Trimmed and title-cased | Exactly 4 regions; DB CHECK constraint enforces it |
| Other | 60 zero-quantity rows, 25 extreme Sales outliers | Zero qty rejected; outliers (>1% off price x qty x discount) recomputed | 60 rejected, 25 corrected |

Row flow: 20,220 raw - 220 duplicates - 100 rejected = **19,900 clean rows**. The full list is in `data/clean/data_quality_log.json`.

## Measurable acceptance criteria
| Criterion | Evidence | Status |
|---|---|---|
| Top 10 products and monthly trend correct | SQL Q2/Q3 results equal an independent pandas groupby (`verify_sql_sqlite.py` asserts it) | Met |
| Total sales matches source within 0.1% | Clean CSV = star-schema SQL = dashboard data = **INR 69,552,050.25** (difference 0.00%) | Met |
| At least 5 KPIs | 6 KPI cards | Met |
| At least 3 slicers | Year, Region, Category | Met |
| Reconciliation of row counts across CSV, Oracle, Power BI | CSV 19,900 = SQL 19,900; Power BI check values listed in the build guide | Met for CSV and SQL; confirm Power BI after building the .pbix |
