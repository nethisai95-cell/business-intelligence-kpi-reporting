# Business Intelligence KPI Reporting — Sales / Operations

## Research question

Which KPIs describe sales and operations performance, how is each KPI
defined so that two people computing it get the same answer, and can
those KPIs be reproduced from a single SQL dataset in Power BI and
Tableau?

## Data

All data is synthetic sample data created for this project. No real
sales, customer, or employer data is used.

- `data/sample_sales.csv` — 24 sales lines, January–February 2026,
  with region, channel, product category, quantity, unit price,
  discount, and order date. This is the same retail domain as
  Project 1, with a different, smaller sample so this project can
  run on its own.
- `sql/01_kpi_datasets.sql` loads the same 24 rows into a table and
  builds two reporting views: `V_SALES_DETAIL` (one row per sale
  line, with revenue) and `V_MONTHLY_KPI` (one row per month and
  region, with the KPIs below).
- `sql/02_kpi_queries.sql` contains the KPI queries in SQL.

## KPI definitions

All definitions are in `sql/01_kpi_datasets.sql` and in the queries,
so the definition and the code cannot drift apart.

| KPI | Definition |
|-----|-----------|
| Total revenue | `SUM(quantity * unit_price * (1 - discount_pct))` |
| Orders | `COUNT(DISTINCT order_id)` |
| Units sold | `SUM(quantity)` |
| Average order value (AOV) | Total revenue / orders |
| Discount rate | `1 - (revenue / SUM(quantity * unit_price))`, reported only when gross sales are greater than zero |
| Revenue by region / channel / category | Total revenue grouped by that dimension, with orders and units shown alongside |
| Month-over-month revenue change | (This month revenue - last month revenue) / last month revenue, computed in `analysis/kpi_analysis.py` and in `sql/02_kpi_queries.sql` query 5 |

## Methods

1. **Reporting dataset:** one detail view and one monthly KPI view,
   both derived from the same base table, so Power BI and Tableau
   read the same numbers.
2. **SQL first:** every KPI is defined in SQL. The Python script in
   `analysis/` only re-computes the same KPIs from the CSV, as a
   reproducibility check. It does not define a new KPI.
3. **Power BI / Tableau:** `powerbi-tableau/README.md` gives the
   steps to connect each tool to the SQL views, and the exact fields
   to use for each visual. No `.pbix` or Tableau workbook file is
   included; the SQL views are the source of truth.
4. **Python — learning / research tool only:** `analysis/kpi_analysis.py`
   uses only the Python standard library. Python is not claimed as
   work experience. The script is a reproducibility tool for this
   portfolio project, in the same way a PhD student might use a
   script to re-check a table.

## Reproducibility — how to run

SQL version:

```sql
-- Run in order, in a development database:
--   sql/01_kpi_datasets.sql
--   sql/02_kpi_queries.sql
```

Python reproducibility check (standard library only, no packages
to install):

```bash
cd business-intelligence-kpi-reporting
python3 analysis/kpi_analysis.py
```

Expected output: total revenue, orders, units, AOV, and revenue by
region and by month, computed from `data/sample_sales.csv`. The
numbers must match the SQL queries on the same sample data.

Power BI / Tableau:

```text
Read powerbi-tableau/README.md, then connect to V_SALES_DETAIL
and V_MONTHLY_KPI in your development database.
```

## Results (on the sample data)

- Sales lines: 24. Orders: 24 distinct order IDs in the sample
  (each line is a separate order in this small sample; the SQL
  still uses `COUNT(DISTINCT order_id)` so the definition is
  correct when an order has more than one line).
- Total revenue, AOV, and the regional and monthly breakdowns are
  computed by the SQL in `sql/02_kpi_queries.sql` and re-computed
  by `analysis/kpi_analysis.py`. The two methods must agree; if
  they do not, the KPI definition has changed and the report is
  not reproducible.
- The monthly breakdown covers January and February 2026 only, so
  the month-over-month change is a single comparison, not a trend.

## Limitations

- Sample data is tiny (24 lines, two months, four regions) and
  cannot support any trend, forecast, or business conclusion.
- No customer, inventory, or cost data is included, so gross
  margin, customer lifetime value, and stock KPIs cannot be
  computed from this dataset.
- Discount rate is a simple aggregate; it does not separate
  promotions from clearance or channel effects.
- Power BI and Tableau visuals are described, not included as
  files, so the visual layout has not been tested in either tool
  in this build.
- The Python script is a reproducibility check, not a production
  pipeline. In production, the SQL views would be the source,
  with a tested ETL / reporting pipeline.

## Future work

- Add a second fact table for returns and a net-revenue KPI.
- Add a date dimension and a full-year sample so seasonality can
  be studied honestly.
- Add a data dictionary and a KPI change log, so a KPI definition
  change is recorded with a date and a reason.
- Add a dashboard mock-up with the exact visuals listed in
  `powerbi-tableau/README.md`, once the SQL views are connected
  in Power BI or Tableau.

## Skills demonstrated

SQL KPI modelling, Power BI / Tableau-ready datasets, KPI
definition and documentation, reproducible analysis, research
writing (question, methods, limitations, future work).
