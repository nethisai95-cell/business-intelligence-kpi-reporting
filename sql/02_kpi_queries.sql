-- Business Intelligence KPI Reporting — 02 KPI queries
-- Run after 01_kpi_datasets.sql. All KPIs use the definitions in
-- the README and in 01_kpi_datasets.sql.

-- 1. Overall KPIs
SELECT
    COUNT(DISTINCT order_id) AS orders,
    SUM(quantity) AS units,
    ROUND(SUM(revenue), 2) AS total_revenue,
    ROUND(SUM(revenue) / NULLIF(COUNT(DISTINCT order_id), 0), 2) AS avg_order_value,
    ROUND(
        1 - SUM(revenue) / NULLIF(SUM(gross_sales), 0), 4
    ) AS discount_rate
FROM V_SALES_DETAIL;

-- 2. Revenue by region
SELECT
    region,
    COUNT(DISTINCT order_id) AS orders,
    SUM(quantity) AS units,
    ROUND(SUM(revenue), 2) AS revenue
FROM V_SALES_DETAIL
GROUP BY region
ORDER BY revenue DESC;

-- 3. Revenue by channel
SELECT
    channel,
    COUNT(DISTINCT order_id) AS orders,
    SUM(quantity) AS units,
    ROUND(SUM(revenue), 2) AS revenue
FROM V_SALES_DETAIL
GROUP BY channel
ORDER BY revenue DESC;

-- 4. Revenue by category
SELECT
    category,
    COUNT(DISTINCT order_id) AS orders,
    SUM(quantity) AS units,
    ROUND(SUM(revenue), 2) AS revenue
FROM V_SALES_DETAIL
GROUP BY category
ORDER BY revenue DESC;

-- 5. Monthly revenue and month-over-month change
--    Two months only in the sample, so this is one comparison, not a trend.
SELECT
    year_num,
    month_num,
    ROUND(SUM(revenue), 2) AS revenue,
    ROUND(
        (SUM(revenue) - LAG(SUM(revenue)) OVER (ORDER BY year_num, month_num))
        / NULLIF(LAG(SUM(revenue)) OVER (ORDER BY year_num, month_num), 0), 4
    ) AS mom_revenue_change
FROM V_MONTHLY_KPI
GROUP BY year_num, month_num
ORDER BY year_num, month_num;

-- 6. Top products by revenue
SELECT
    product_name,
    category,
    SUM(quantity) AS units,
    ROUND(SUM(revenue), 2) AS revenue
FROM V_SALES_DETAIL
GROUP BY product_name, category
ORDER BY revenue DESC;
