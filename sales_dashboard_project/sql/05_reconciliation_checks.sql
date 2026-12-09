-- Row-count and total reconciliation. Expected values come from data/clean/data_quality_log.json.
SELECT 'fact_sales rows'  AS check_name, COUNT(*)   AS actual, 19900       AS expected FROM fact_sales
UNION ALL SELECT 'total sales',   ROUND(SUM(sales),2), 69552050.25 FROM fact_sales
UNION ALL SELECT 'orphan product FK', COUNT(*), 0 FROM fact_sales f WHERE NOT EXISTS (SELECT 1 FROM dim_product p WHERE p.product_key=f.product_key)
UNION ALL SELECT 'orphan date FK',    COUNT(*), 0 FROM fact_sales f WHERE NOT EXISTS (SELECT 1 FROM dim_date d WHERE d.date_key=f.date_key)
UNION ALL SELECT 'negative sales',    COUNT(*), 0 FROM fact_sales WHERE sales < 0
UNION ALL SELECT 'sales <> price*qty*(1-disc) (> 1 paisa rounding)', COUNT(*), 0 FROM fact_sales WHERE ABS(sales - ROUND(unit_price*quantity*(1-discount),2)) > 0.011;
