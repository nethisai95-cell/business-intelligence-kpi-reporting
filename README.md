# Business Intelligence KPI Reporting — Sales / Operations

A small, fully reproducible KPI reporting project: sales KPIs defined once
in SQL, served to Power BI and Tableau from two reporting views, and
independently re-checked with a Python script. Every number in this README
is verified against the sample data — if the SQL and the Python check ever
disagree, the report is not reproducible and must not be published.

## Problem

Sales and operations teams need a small set of KPIs — revenue, orders,
average order value, discount rate, month-over-month change — that mean
the same thing no matter who computes them. In practice the same KPI is
often defined slightly differently in SQL, in a spreadsheet, and in a
dashboard, so two reports disagree and nobody knows which one is right.

This project fixes the definition in one place (SQL), serves it to the
dashboards from views, and proves the numbers with an independent
re-check.

## Real-world use case

A retail or operations analyst needs a monthly KPI pack: total revenue,
orders, units, average order value, discount rate, and revenue by region,
channel, and category, with a month-over-month comparison. The analyst
builds the dataset once in SQL, points Power BI and Tableau at the same
views so both tools show the same numbers, and re-runs the checks before
each refresh so a definition change or a bad load is caught before the
report goes out.

## Architecture

```mermaid
flowchart LR
    CSV["data/sample_sales.csv<br/>24 synthetic sales lines"] --> BASE["Base table<br/>(sql/01_kpi_datasets.sql)"]
    BASE --> DETAIL["V_SALES_DETAIL<br/>one row per sale line,<br/>with revenue"]
    BASE --> MONTHLY["V_MONTHLY_KPI<br/>one row per month<br/>and region, with KPIs"]
    DETAIL --> BI["Power BI"]
    DETAIL --> TAB["Tableau"]
    MONTHLY --> BI
    MONTHLY --> TAB
    CSV -. "independent<br/>reproducibility check" .-> PY["analysis/kpi_analysis.py<br/>Python, stdlib only"]
    PY -. "must agree with SQL" .-> DETAIL
```

- **Source of truth:** the SQL views `V_SALES_DETAIL` and
  `V_MONTHLY_KPI`, created by `sql/01_kpi_datasets.sql`. Power BI and
  Tableau read the views — never a hand-built extract or a spreadsheet.
- **KPI definitions:** written in the SQL itself, so the definition and
  the code cannot drift apart.
- **Independent check:** `analysis/kpi_analysis.py` re-computes the same
  KPIs from the CSV. It defines no KPI of its own. SQL and Python must
  agree; `tests/test_kpi_reconciliation.py` enforces this automatically.

## Tech stack

| Layer | Technology |
|-------|-----------|
| Data | Synthetic sample CSV (24 lines, Jan–Feb 2026) |
| KPI modelling | SQL — base table + two reporting views |
| Dashboards | Power BI / Tableau, connected to the SQL views |
| Reproducibility check | Python 3, standard library only |
| Tests | Python `unittest` (stdlib only), run by GitHub Actions |
| CI | GitHub Actions (`.github/workflows/ci.yml`) |

> **Python — learning / research tool only.** Python is used here only
> to re-compute the KPIs from the CSV sample data, in the same way a
> PhD student might use a script to re-check a table. It is **not**
> claimed as work experience. The KPIs are defined in SQL.

## How to run end to end

Prerequisites: a SQL database you can create tables and views in, and
Python 3 (no packages to install). See `docs/RUNBOOK.md` for the full
runbook, including DEV / TEST / PROD setup with separate databases.

```bash
cd business-intelligence-kpi-reporting

# 1. Build the dataset and views (in your development database, in order)
#    sql/01_kpi_datasets.sql
#    sql/02_kpi_queries.sql

# 2. Independent Python reproducibility check (stdlib only)
python3 analysis/kpi_analysis.py

# 3. Automated reconciliation tests
python3 tests/test_kpi_reconciliation.py
#    or, if pytest is installed:
python3 -m pytest tests/ -v

# 4. Connect Power BI / Tableau to V_SALES_DETAIL and V_MONTHLY_KPI
#    (see powerbi-tableau/README.md)
```

## KPI definitions

All definitions live in `sql/01_kpi_datasets.sql`. This table is a copy
for readers; if it disagrees with the SQL, the SQL wins.

| KPI | Definition |
|-----|-----------|
| Total revenue | `SUM(quantity * unit_price * (1 - discount_pct))` |
| Orders | `COUNT(DISTINCT order_id)` |
| Units sold | `SUM(quantity)` |
| Average order value (AOV) | Total revenue / orders |
| Discount rate | `1 - (revenue / SUM(quantity * unit_price))`, reported only when gross sales are greater than zero |
| Revenue by region / channel / category | Total revenue grouped by that dimension, with orders and units shown alongside |
| Month-over-month revenue change | (This month revenue − last month revenue) / last month revenue |

Any change to a definition needs a dated entry in
`docs/KPI_CHANGELOG.md` — see `CONTRIBUTING.md`.

## Results from sample data

Verified on `data/sample_sales.csv` — 24 sales lines, January–February
2026, four regions. The SQL queries and the Python check produce the
same numbers.

| KPI | Value |
|-----|-------|
| Orders | 24 |
| Units sold | 125 |
| Total revenue | $9,430.76 |
| Average order value (AOV) | $392.95 |
| Discount rate | 0.0266 |
| Revenue — Jan 2026 | $5,053.88 |
| Revenue — Feb 2026 | $4,376.88 |
| Month-over-month revenue change (Feb vs Jan) | −0.134 |

Note: each of the 24 lines is a separate order in this small sample,
so orders = 24. The SQL still uses `COUNT(DISTINCT order_id)`, so the
definition stays correct when an order has more than one line.

## Reconciliation

SQL vs Python must agree. This is the project's main data quality gate,
enforced by `tests/test_kpi_reconciliation.py` and by CI on every push
and pull request:

- Recomputes every KPI above from `data/sample_sales.csv`.
- Checks the output of `analysis/kpi_analysis.py` prints the same values.
- Prints `PASS` and exits 0 on success, `FAIL` and exits non-zero on
  any mismatch.

If the check fails, the KPI definition has drifted between SQL and
Python, or the data has changed — stop and investigate. See the
failure and recovery steps in `docs/RUNBOOK.md`.

## Limitations

- Sample data is tiny (24 lines, two months, four regions) and cannot
  support any trend, forecast, or business conclusion. The
  month-over-month change is a single comparison, not a trend.
- No customer, inventory, or cost data is included, so gross margin,
  customer lifetime value, and stock KPIs cannot be computed from this
  dataset.
- Discount rate is a simple aggregate; it does not separate promotions
  from clearance or channel effects.
- Power BI and Tableau visuals are described, not included as files, so
  the visual layout has not been tested in either tool in this build.
- The Python script is a reproducibility check, not a production
  pipeline. This project is a portfolio / learning project: it is not
  a production deployment, and no production deployment is claimed.

## Future work

- Add a second fact table for returns and a net-revenue KPI.
- Add a date dimension and a full-year sample so seasonality can be
  studied honestly.
- Add a dashboard mock-up with the exact visuals listed in
  `powerbi-tableau/README.md`, once the SQL views are connected in
  Power BI or Tableau.

## Project structure

```text
business-intelligence-kpi-reporting/
├── LICENSE
├── CONTRIBUTING.md
├── README.md
├── .gitignore
├── .github/workflows/ci.yml      # CI: SQL files, Python check, tests, CSV counts, secret scan
├── data/
│   └── sample_sales.csv         # 24 synthetic sales lines, Jan–Feb 2026
├── sql/
│   ├── 01_kpi_datasets.sql      # base table + V_SALES_DETAIL + V_MONTHLY_KPI
│   └── 02_kpi_queries.sql       # the KPI queries
├── analysis/
│   └── kpi_analysis.py          # Python reproducibility check (stdlib only)
├── tests/
│   └── test_kpi_reconciliation.py  # SQL vs Python reconciliation tests
├── docs/
│   ├── RUNBOOK.md               # setup, execution order, quality gates, recovery
│   └── KPI_CHANGELOG.md         # dated KPI definition change log (v1.0, 2026-11-30)
└── powerbi-tableau/
    └── README.md                # connection steps and visuals for Power BI / Tableau
```

## Skills demonstrated

SQL KPI modelling, Power BI / Tableau-ready datasets, KPI definition
and documentation, reproducible analysis, automated reconciliation
testing, CI, research writing (question, methods, limitations, future
work).

## License

MIT — see [LICENSE](LICENSE).
