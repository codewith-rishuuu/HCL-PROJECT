-- Analysis queries: ANSI and Oracle compatible, no vendor-specific functions, so they also run in SQLite for testing.
-- Q1 Headline KPIs
SELECT SUM(f.sales) AS total_sales, COUNT(*) AS total_orders, ROUND(AVG(f.sales),2) AS avg_order_value,
       SUM(f.quantity) AS units_sold,
       COUNT(DISTINCT CASE WHEN c.customer_id <> 'C_UNKNOWN' THEN f.customer_key END) AS identified_customers
FROM fact_sales f JOIN dim_customer c ON c.customer_key = f.customer_key;

-- Q2 Top 10 products by sales (RANK window function)
SELECT * FROM (
  SELECT p.product_name, p.category, SUM(f.sales) AS total_sales,
         RANK() OVER (ORDER BY SUM(f.sales) DESC) AS sales_rank
  FROM fact_sales f JOIN dim_product p ON p.product_key = f.product_key
  GROUP BY p.product_name, p.category
) WHERE sales_rank <= 10 ORDER BY sales_rank;

-- Q3 Monthly sales trend with month-over-month growth (LAG)
SELECT year, month_num, monthly_sales,
       LAG(monthly_sales) OVER (ORDER BY year, month_num) AS prev_month_sales,
       ROUND(100*(monthly_sales - LAG(monthly_sales) OVER (ORDER BY year, month_num))
             / LAG(monthly_sales) OVER (ORDER BY year, month_num), 2) AS mom_growth_pct
FROM (SELECT d.year, d.month_num, SUM(f.sales) AS monthly_sales
      FROM fact_sales f JOIN dim_date d ON d.date_key = f.date_key
      GROUP BY d.year, d.month_num)
ORDER BY year, month_num;

-- Q4 Regional performance and share of total
SELECT g.region, SUM(f.sales) AS total_sales, COUNT(*) AS orders,
       ROUND(100*SUM(f.sales)/SUM(SUM(f.sales)) OVER (), 2) AS pct_of_total
FROM fact_sales f JOIN dim_geography g ON g.geo_key = f.geo_key
GROUP BY g.region ORDER BY total_sales DESC;

-- Q5 Category sales by year with year-over-year growth
SELECT category, year, yearly_sales,
       ROUND(100*(yearly_sales - LAG(yearly_sales) OVER (PARTITION BY category ORDER BY year))
             / LAG(yearly_sales) OVER (PARTITION BY category ORDER BY year), 2) AS yoy_growth_pct
FROM (SELECT p.category, d.year, SUM(f.sales) AS yearly_sales
      FROM fact_sales f JOIN dim_product p ON p.product_key=f.product_key
                        JOIN dim_date d ON d.date_key=f.date_key
      GROUP BY p.category, d.year)
ORDER BY category, year;

-- Q6 Top 3 products inside every region (PARTITION BY)
SELECT * FROM (
  SELECT g.region, p.product_name, SUM(f.sales) AS total_sales,
         ROW_NUMBER() OVER (PARTITION BY g.region ORDER BY SUM(f.sales) DESC) AS rn
  FROM fact_sales f JOIN dim_geography g ON g.geo_key=f.geo_key JOIN dim_product p ON p.product_key=f.product_key
  GROUP BY g.region, p.product_name
) WHERE rn <= 3 ORDER BY region, rn;

-- Q7 Running (cumulative) sales within each year
SELECT year, month_num, monthly_sales,
       SUM(monthly_sales) OVER (PARTITION BY year ORDER BY month_num) AS ytd_sales
FROM (SELECT d.year, d.month_num, SUM(f.sales) AS monthly_sales
      FROM fact_sales f JOIN dim_date d ON d.date_key=f.date_key GROUP BY d.year, d.month_num)
ORDER BY year, month_num;

-- Q8 Discount band impact
SELECT CASE WHEN discount = 0 THEN '0% (none)' WHEN discount <= 0.10 THEN '5-10%' ELSE '15-20%' END AS discount_band,
       COUNT(*) AS orders, SUM(sales) AS total_sales, ROUND(AVG(quantity),2) AS avg_qty
FROM fact_sales GROUP BY CASE WHEN discount = 0 THEN '0% (none)' WHEN discount <= 0.10 THEN '5-10%' ELSE '15-20%' END
ORDER BY 1;

-- Q9 Customer segment and payment-mode mix
SELECT c.segment, f.payment_mode, SUM(f.sales) AS total_sales, COUNT(*) AS orders
FROM fact_sales f JOIN dim_customer c ON c.customer_key=f.customer_key
GROUP BY c.segment, f.payment_mode ORDER BY c.segment, total_sales DESC;
