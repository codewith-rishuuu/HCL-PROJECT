# Power BI build guide (about 45 minutes)

The interactive HTML dashboard in `dashboard/` is a working preview of the design. Build the `.pbix` below in Power BI Desktop for submission.

## 1. Connect
**Option A (Oracle):** Get Data > Oracle Database > server `localhost:1521/XEPDB1` > Import mode > select views `VW_SALES_DETAIL`, `VW_MONTHLY_SALES`, `VW_TOP_PRODUCTS` (or the five star-schema tables).
**Option B (no Oracle):** Get Data > Text/CSV > load the five files in `data/clean/` (`fact_sales`, `dim_date`, `dim_product`, `dim_geography`, `dim_customer`).

## 2. Model (Model view)
Create one-to-many relationships, single direction, dimension to fact:
`dim_date[Date_Key] -> fact_sales[Date_Key]`, `dim_product[Product_Key]`, `dim_geography[Geo_Key]`, `dim_customer[Customer_Key]`.
Mark `dim_date` as the date table (use `Full_Date`, set data type Date). Sort `Month_Name` by `Month_Num`.

## 3. DAX measures (create in a table called `_Measures`)
```DAX
Total Sales      = SUM ( fact_sales[Sales] )
Total Orders     = DISTINCTCOUNT ( fact_sales[Order_ID] )
Avg Order Value  = DIVIDE ( [Total Sales], [Total Orders] )
Units Sold       = SUM ( fact_sales[Quantity] )
List Value       = SUMX ( fact_sales, fact_sales[Unit_Price] * fact_sales[Quantity] )
Discount %       = 1 - DIVIDE ( [Total Sales], [List Value] )
Sales LY         = CALCULATE ( [Total Sales], SAMEPERIODLASTYEAR ( dim_date[Full_Date] ) )
YoY Growth %     = DIVIDE ( [Total Sales] - [Sales LY], [Sales LY] )
Sales MoM %      = VAR prev = CALCULATE ( [Total Sales], DATEADD ( dim_date[Full_Date], -1, MONTH ) )
                   RETURN DIVIDE ( [Total Sales] - prev, prev )
Sales YTD        = TOTALYTD ( [Total Sales], dim_date[Full_Date] )
Region Share %   = DIVIDE ( [Total Sales], CALCULATE ( [Total Sales], ALL ( dim_geography ) ) )
Product Rank     = RANKX ( ALL ( dim_product[Product_Name] ), [Total Sales], , DESC )
```

## 4. Report page layout
| Visual | Fields |
|---|---|
| 6 KPI cards | Total Sales (with YoY Growth % as callout), Total Orders, Avg Order Value, Units Sold, Discount %, Sales MoM % |
| Line chart (trend) | Axis `dim_date[Month_Name]`, Legend `dim_date[Year]`, Values `Total Sales` |
| Bar chart: Top 10 products | Axis `Product_Name`, Values `Total Sales`, Filter pane: Top N = 10 by `Total Sales` |
| Bar chart: region | Axis `Region`, Values `Total Sales` |
| Donut or bar: category | Legend `Category`, Values `Total Sales` |
| Matrix (drill-down) | Rows Region > City, Columns Year, Values Total Sales |
| Slicers (3+) | `dim_date[Year]` (tile), `dim_geography[Region]` (tile), `dim_product[Category]` (dropdown), optional `dim_customer[Segment]` |

Drill-down: on the Region bar chart add `City` under Axis and enable the drill-down arrow, or use a drill-through page filtered by Product.
Enable Edit interactions so clicking a bar cross-filters the other visuals.

## 5. Validation (screenshot each for your report)
Cards with no slicer selected must show **Total Sales = 69,552,050.25**, **Orders = 19,900**, **Units = 38,428**. Top-10 table must equal `docs/sql_verification_output.txt`.
Then save as `powerbi/Sales_Performance_Dashboard.pbix`.
