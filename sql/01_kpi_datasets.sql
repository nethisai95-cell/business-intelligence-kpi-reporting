-- Business Intelligence KPI Reporting — 01 KPI datasets
-- Synthetic sample data only. 24 sales lines, January–February 2026.
--
-- KPI definitions (also in the README):
--   revenue      = quantity * unit_price * (1 - discount_pct)
--   gross sales  = quantity * unit_price
--   orders       = COUNT(DISTINCT order_id)
--   AOV          = revenue / orders

CREATE TABLE SALES_DETAIL (
    order_id VARCHAR(20) NOT NULL,
    order_date DATE NOT NULL,
    region VARCHAR(50),
    channel VARCHAR(50),
    category VARCHAR(50),
    product_name VARCHAR(100),
    quantity INT,
    unit_price NUMBER(10, 2),
    discount_pct NUMBER(5, 4)
);

INSERT INTO SALES_DETAIL (order_id, order_date, region, channel, category, product_name, quantity, unit_price, discount_pct) VALUES
('O001', DATE '2026-01-05', 'South', 'Online', 'Electronics', 'Wireless Headphones', 10, 79.99, 0.0000),
('O002', DATE '2026-01-05', 'South', 'Store', 'Furniture', 'Office Chair', 2, 199.99, 0.0500),
('O003', DATE '2026-01-06', 'South', 'Online', 'Electronics', 'Laptop Stand', 5, 49.99, 0.0000),
('O004', DATE '2026-01-07', 'West', 'Online', 'Furniture', 'Standing Desk', 1, 349.99, 0.1000),
('O005', DATE '2026-01-08', 'Midwest', 'Store', 'Sports', 'Running Shoes', 4, 119.99, 0.0000),
('O006', DATE '2026-01-12', 'South', 'Online', 'Home Goods', 'Coffee Maker', 6, 89.99, 0.0500),
('O007', DATE '2026-01-12', 'West', 'Store', 'Electronics', 'Wireless Headphones', 8, 79.99, 0.0000),
('O008', DATE '2026-01-15', 'South', 'Store', 'Home Goods', 'Blender', 3, 59.99, 0.0000),
('O009', DATE '2026-01-18', 'South', 'Online', 'Sports', 'Yoga Mat', 12, 29.99, 0.1000),
('O010', DATE '2026-01-20', 'South', 'Online', 'Furniture', 'Office Chair', 3, 199.99, 0.0000),
('O011', DATE '2026-01-22', 'West', 'Online', 'Electronics', 'Laptop Stand', 7, 49.99, 0.0500),
('O012', DATE '2026-01-25', 'Midwest', 'Store', 'Sports', 'Running Shoes', 2, 119.99, 0.0000),
('O013', DATE '2026-02-02', 'South', 'Online', 'Home Goods', 'Coffee Maker', 4, 89.99, 0.0000),
('O014', DATE '2026-02-03', 'West', 'Store', 'Electronics', 'Laptop Stand', 6, 49.99, 0.0000),
('O015', DATE '2026-02-05', 'South', 'Online', 'Electronics', 'Wireless Headphones', 9, 79.99, 0.0500),
('O016', DATE '2026-02-08', 'Midwest', 'Store', 'Sports', 'Yoga Mat', 10, 29.99, 0.0000),
('O017', DATE '2026-02-10', 'South', 'Online', 'Furniture', 'Standing Desk', 1, 349.99, 0.1000),
('O018', DATE '2026-02-12', 'South', 'Store', 'Home Goods', 'Blender', 5, 59.99, 0.0000),
('O019', DATE '2026-02-15', 'West', 'Online', 'Furniture', 'Office Chair', 2, 199.99, 0.0500),
('O020', DATE '2026-02-18', 'Midwest', 'Store', 'Sports', 'Running Shoes', 3, 119.99, 0.0000),
('O021', DATE '2026-02-20', 'South', 'Online', 'Electronics', 'Laptop Stand', 4, 49.99, 0.0000),
('O022', DATE '2026-02-22', 'South', 'Store', 'Home Goods', 'Coffee Maker', 7, 89.99, 0.0500),
('O023', DATE '2026-02-25', 'West', 'Online', 'Sports', 'Yoga Mat', 6, 29.99, 0.0000),
('O024', DATE '2026-02-27', 'Midwest', 'Store', 'Electronics', 'Wireless Headphones', 5, 79.99, 0.0000);

-- Detail view: one row per sale line, with revenue and gross sales.
CREATE OR REPLACE VIEW V_SALES_DETAIL AS
SELECT
    order_id,
    order_date,
    region,
    channel,
    category,
    product_name,
    quantity,
    unit_price,
    discount_pct,
    quantity * unit_price AS gross_sales,
    ROUND(quantity * unit_price * (1 - discount_pct), 2) AS revenue
FROM SALES_DETAIL;

-- Monthly KPI view: one row per month and region.
CREATE OR REPLACE VIEW V_MONTHLY_KPI AS
SELECT
    EXTRACT(YEAR FROM order_date) AS year_num,
    EXTRACT(MONTH FROM order_date) AS month_num,
    region,
    COUNT(DISTINCT order_id) AS orders,
    SUM(quantity) AS units,
    ROUND(SUM(quantity * unit_price * (1 - discount_pct)), 2) AS revenue,
    ROUND(
        SUM(quantity * unit_price * (1 - discount_pct))
        / NULLIF(COUNT(DISTINCT order_id), 0), 2
    ) AS avg_order_value
FROM SALES_DETAIL
GROUP BY EXTRACT(YEAR FROM order_date), EXTRACT(MONTH FROM order_date), region;
