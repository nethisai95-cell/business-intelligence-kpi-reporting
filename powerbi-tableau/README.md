# Power BI / Tableau — How to Build the Dashboard

No `.pbix` or Tableau workbook file is included. The SQL views are
the source of truth; build the visuals from them so the numbers in
the dashboard always match the SQL.

## Source

Connect to your development database and use these views:

- `V_SALES_DETAIL` — one row per sale line, with `revenue` and
  `gross_sales`. Use this for detail tables and for revenue by
  region, channel, category, and product.
- `V_MONTHLY_KPI` — one row per month and region, with `orders`,
  `units`, `revenue`, and `avg_order_value`. Use this for the
  monthly trend.

## Power BI steps

1. Get Data > SQL Server / Snowflake, enter the development server
   and database, and select `V_SALES_DETAIL` and `V_MONTHLY_KPI`.
2. Do not import the base `SALES_DETAIL` table for reporting; use
   the views so the KPI definitions are the same as in the SQL.
3. Create these measures in DAX, matching the SQL definitions:
   - `Total Revenue = SUM(V_SALES_DETAIL[revenue])`
   - `Orders = DISTINCTCOUNT(V_SALES_DETAIL[order_id])`
   - `AOV = DIVIDE([Total Revenue], [Orders])`
4. Visuals:
   - KPI cards: Total Revenue, Orders, Units, AOV
   - Bar chart: Revenue by Region
   - Bar chart: Revenue by Category
   - Line chart: Revenue by Month (from `V_MONTHLY_KPI`)
   - Table: Top Products by Revenue

## Tableau steps

1. Connect to the same development database and drag in
   `V_SALES_DETAIL` and `V_MONTHLY_KPI`.
2. Create these calculated fields, matching the SQL definitions:
   - `Total Revenue = SUM([revenue])`
   - `Orders = COUNTD([order_id])`
   - `AOV = [Total Revenue] / [Orders]`
3. Visuals: the same five visuals as Power BI above — KPI text,
   Revenue by Region, Revenue by Category, Revenue by Month,
   Top Products by Revenue.

## What not to do

- Do not re-define a KPI in the BI tool with a different formula
  from the SQL. If a KPI needs to change, change the SQL view
  first, then refresh the dashboard.
- Do not use the sample data to claim a business trend. The sample
  covers January–February 2026 only.
