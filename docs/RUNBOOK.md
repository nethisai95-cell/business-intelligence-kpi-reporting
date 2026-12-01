# Runbook — Business Intelligence KPI Reporting

How to set up, run, check, and recover the KPI reporting in this
project. This is a portfolio / learning project, not a deployed
production system: the environments below describe how the same
material would be run safely, and the DEV environment is the one
actually used here.

## 1. Prerequisites

- A SQL database you can create tables and views in (the SQL is
  written for a standard relational database; adapt the dialect only
  in `sql/01_kpi_datasets.sql` and record the change in
  `docs/KPI_CHANGELOG.md`).
- Python 3 (standard library only — no packages to install).
- Power BI Desktop or Tableau Desktop, only if you want to build the
  visuals in `powerbi-tableau/README.md`.
- No credentials, connection strings, or real data are stored in this
  repository. Keep database credentials in your database tool or in
  environment variables, never in a file in this repo.

## 2. Environment setup — DEV / TEST / PROD

Use **separate databases** for each environment. Never point a test
or a rebuild at the database a report reads from.

| Environment | Purpose | Database |
|-------------|---------|----------|
| DEV | Build and change the SQL views and KPI definitions | `bi_kpi_dev` (or your local equivalent) |
| TEST | Verify a change before it is used anywhere else | `bi_kpi_test` |
| PROD | The database the dashboards read from | `bi_kpi_prod` |

Rules:

1. Develop and change KPI definitions in DEV only.
2. Promote a change to TEST, run the full check in section 5, and
   only then promote the same SQL to PROD.
3. The SQL views are the source of truth. Power BI and Tableau read
   the views — never a hand-built extract, a spreadsheet, or a
   one-off query result.
4. The sample CSV (`data/sample_sales.csv`) is synthetic data for
   DEV/TEST only. Real data, if ever used, is loaded through the
   database's own loading process, never committed to this repo.
5. Python is a learning / research tool only in this project: it
   independently re-computes the KPIs from the CSV as a
   reproducibility check. It is not the reporting pipeline and is
   not claimed as work experience.

## 3. Execution order

Run in this order, in the target environment's database:

1. `sql/01_kpi_datasets.sql` — loads the sample data into the base
   table and creates the two reporting views:
   - `V_SALES_DETAIL` — one row per sale line, with revenue.
   - `V_MONTHLY_KPI` — one row per month and region, with the KPIs.
2. `sql/02_kpi_queries.sql` — the KPI queries, run against the views.
3. `python3 analysis/kpi_analysis.py` — the independent Python
   reproducibility check, run from the project root.
4. `python3 tests/test_kpi_reconciliation.py` — the automated
   reconciliation test (see section 5).
5. Refresh Power BI / Tableau from the views (see section 8).

Never run step 2 before step 1, and never refresh a dashboard before
step 4 passes.

## 4. KPI definition table

The definitions in `sql/01_kpi_datasets.sql` are authoritative. This
table is a copy for readers; if it disagrees with the SQL, the SQL
wins and this table must be corrected.

| KPI | Definition |
|-----|-----------|
| Total revenue | `SUM(quantity * unit_price * (1 - discount_pct))` |
| Orders | `COUNT(DISTINCT order_id)` |
| Units sold | `SUM(quantity)` |
| Average order value (AOV) | Total revenue / orders |
| Discount rate | `1 - (revenue / SUM(quantity * unit_price))`, reported only when gross sales are greater than zero |
| Revenue by region / channel / category | Total revenue grouped by that dimension, with orders and units shown alongside |
| Month-over-month revenue change | (This month revenue − last month revenue) / last month revenue |

Any change to a definition follows the change process in
`CONTRIBUTING.md` and gets a dated entry in `docs/KPI_CHANGELOG.md`.

## 5. Data quality gates

Run these before any dashboard refresh or promotion to the next
environment. **Stop on any failure — do not publish or promote.**

1. **Row count:** the base table holds exactly the rows loaded
   (24 sales lines in the sample data). A mismatch means the load
   is incomplete or duplicated.
2. **SQL vs Python reconciliation (the main gate):** the SQL queries
   in `sql/02_kpi_queries.sql` and the Python check in
   `analysis/kpi_analysis.py` must agree on every KPI. Run:
   ```bash
   python3 tests/test_kpi_reconciliation.py
   ```
   Expected: `PASS`. If it prints `FAIL`, the KPI definition has
   drifted between SQL and Python, or the data has changed — stop
   and investigate (see section 6). The expected values on the
   sample data are: 24 orders, 125 units, total revenue $9,430.76,
   AOV $392.95, discount rate 0.0266, Jan 2026 $5,053.88,
   Feb 2026 $4,376.88, MoM −0.134.
3. **No nulls in key fields:** `order_id`, `quantity`, `unit_price`,
   and `order_date` must not be null in the base table.
4. **No negative values:** `quantity` and `unit_price` must be
   ≥ 0; `discount_pct` must be between 0 and 1.
5. **No secrets or real data:** confirm no credential, connection
   string, or non-sample data has been added to the repo
   (`git status` / the CI secret scan).

## 6. Failure and recovery

| Symptom | Likely cause | Recovery |
|---------|--------------|----------|
| `test_kpi_reconciliation.py` prints FAIL | KPI definition drifted between SQL and Python, or the sample data changed | Compare the SQL definition in `sql/01_kpi_datasets.sql` with the Python computation in `analysis/kpi_analysis.py`; fix the drift (not the test), re-run the test, and record any definition change in `docs/KPI_CHANGELOG.md` |
| SQL view creation fails | Script run out of order, or the base table already exists from a partial run | Drop the views and the base table in the DEV database, then re-run `01_kpi_datasets.sql` from the start |
| Row count is not 24 on the sample data | Load ran twice, or the CSV was edited | Truncate / drop and reload the base table from `data/sample_sales.csv` only; never hand-edit rows in the table |
| Python check fails to find the CSV | Run from the wrong directory | Run from the project root (`business-intelligence-kpi-reporting/`); the script locates the CSV relative to itself, but the documented working directory is the project root |
| Dashboard shows different numbers from SQL | Dashboard is reading a stale extract or the wrong database | Re-point the dashboard at the views in the correct environment's database (section 2) and refresh; never fix the numbers in the dashboard |

General rule: the views are rebuilt from the base table, and the
base table is rebuilt from the source file. If anything is in doubt,
rebuild from the source rather than patching a view or a number.

## 7. Logging expectations

- Keep a short run log for each execution: date, environment (DEV /
  TEST / PROD), scripts run, row count loaded, and the result of the
  reconciliation test (PASS/FAIL). Store run logs outside the repo
  (they are ignored by `.gitignore` via `*.log`).
- Log the exact SQL file versions used (commit hash if in git).
- Log any KPI definition change with its `docs/KPI_CHANGELOG.md`
  version and date.
- Never log credentials, connection strings, or personal data.

## 8. Power BI / Tableau refresh notes

- Both tools connect to the SQL views `V_SALES_DETAIL` and
  `V_MONTHLY_KPI` — never to the raw CSV and never to a local
  extract. See `powerbi-tableau/README.md` for the connection steps
  and the exact fields for each visual.
- Refresh only after the data quality gates in section 5 pass.
- After a KPI definition change, refresh the data source in the
  tool and check that the visuals still show the reconciled numbers
  from section 5. If a visual's number disagrees with the SQL
  result, the visual's field or filter is wrong — the SQL result
  is the reference.
- Do not save or commit `.pbix`, `.twbx`, `.tde`, or `.hyper` files
  to this repository (they are in `.gitignore`).
