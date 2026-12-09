# Loading the cleaned CSVs into Oracle

Load order matters (dimensions first). Pick ONE method.

## A. SQL Developer (easiest for training)
Right-click each table → Import Data → choose the CSV from `data/clean/` → "Header" ticked →
for `dim_date.full_date` set format `YYYY-MM-DD`. Order: dim_date, dim_product, dim_geography, dim_customer, fact_sales.

## B. SQL*Loader (control files below). Example:
    sqlldr userid=USER/PWD@//localhost:1521/XEPDB1 control=ctl/dim_date.ctl log=dim_date.log
Control file for the date dimension (others follow the same pattern with their columns):
    OPTIONS (SKIP=1)
    LOAD DATA INFILE '../data/clean/dim_date.csv' APPEND INTO TABLE dim_date
    FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
    (date_key, full_date DATE "YYYY-MM-DD", year, quarter, month_num, month_name, day_name)
    -- dim_product : (product_key, category, product_name)
    -- dim_geography: (geo_key, region, city)
    -- dim_customer : (customer_key, customer_id, segment)
    -- fact_sales   : (order_id, date_key, customer_key, product_key, geo_key, payment_mode, unit_price, quantity, discount, sales)

## C. After loading, run `05_reconciliation_checks.sql` and compare with `data/clean/data_quality_log.json`.
