# Problem statement and KPI definitions

**Problem.** A multi-category online retailer sells across four regions (North, South, East, West) but its order data arrives with duplicates, missing values, mixed date formats and sign errors, so management cannot trust or quickly read sales performance. Build a pipeline that cleans the data, stores it in an Oracle star schema and exposes a Power BI dashboard that answers: what sold, where, when, and how much discounting costs.

**Business questions.** (1) Which products and categories drive revenue? (2) Which regions over- or under-perform? (3) How does sales trend month to month and year on year? (4) How much revenue is given away as discount, and does discounting lift basket size?

| KPI | Definition | Source |
|---|---|---|
| Total Sales | Sum of `Sales` (INR, after discount) | `SUM(fact_sales.sales)` |
| Total Orders | Count of distinct `Order_ID` | `COUNT(*)` |
| Average Order Value | Total Sales / Total Orders | |
| Units Sold | Sum of `Quantity` | |
| Discount % | 1 - Total Sales / sum(Unit_Price x Quantity) | measures revenue given away |
| YoY Growth % | (Sales this year / Sales prior year) - 1 | |
| MoM Growth % | (Sales this month / prior month) - 1 | |

**Scope.** Jan 2023 to Dec 2024, 28 products, 5 categories, 16 cities, 2,498 identified customers.
