-- Reporting views: connect Power BI to these (Get Data > Oracle Database) instead of raw tables.
CREATE OR REPLACE VIEW vw_sales_detail AS
SELECT f.order_id, d.full_date AS order_date, d.year, d.quarter, d.month_num, d.month_name, d.day_name,
       g.region, g.city, p.category, p.product_name, c.customer_id, c.segment, f.payment_mode,
       f.unit_price, f.quantity, f.discount, f.sales
FROM fact_sales f
JOIN dim_date d ON d.date_key=f.date_key JOIN dim_geography g ON g.geo_key=f.geo_key
JOIN dim_product p ON p.product_key=f.product_key JOIN dim_customer c ON c.customer_key=f.customer_key;

CREATE OR REPLACE VIEW vw_monthly_sales AS
SELECT year, month_num, month_name, region, category, SUM(sales) AS total_sales, COUNT(*) AS orders, SUM(quantity) AS units
FROM vw_sales_detail GROUP BY year, month_num, month_name, region, category;

CREATE OR REPLACE VIEW vw_top_products AS
SELECT product_name, category, total_sales, sales_rank FROM (
  SELECT product_name, category, SUM(sales) AS total_sales, RANK() OVER (ORDER BY SUM(sales) DESC) AS sales_rank
  FROM vw_sales_detail GROUP BY product_name, category) WHERE sales_rank <= 10;
