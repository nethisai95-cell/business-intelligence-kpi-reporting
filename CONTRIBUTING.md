# Contributing to Business Intelligence KPI Reporting

Thank you for proposing a change. This project is a portfolio / learning
project: it uses only synthetic sample data, and the KPI definitions are the
contract. Please keep contributions small, documented, and reproducible.

## How to propose a change

1. Fork the repository and create a branch from `main`
   (e.g. `fix/kpi-rounding` or `docs/runbook-clarify`).
2. Make the change, and run the checks locally before opening a pull
   request:
   - `python3 analysis/kpi_analysis.py` — the reproducibility check must
     still print the expected results.
   - `python3 tests/test_kpi_reconciliation.py` — must print `PASS`.
   - Confirm the SQL files still run in order
     (`sql/01_kpi_datasets.sql`, then `sql/02_kpi_queries.sql`) and the
     SQL results still agree with the Python results.
3. Open a pull request with:
   - a short description of **what** changed and **why**;
   - the output of the two commands above;
   - any change to a KPI definition (see below).
4. A pull request that changes a KPI definition, a view, or the sample
   data must also update the KPI change log (see below) and the README
   KPI definitions table in the same pull request.

## KPI definition changes — required change log entry

KPI definitions are the source of truth for every report built on this
project. A change to any KPI definition (formula, rounding, grouping,
or the meaning of a term such as "order" or "revenue") is **not** a
silent edit. It requires:

1. A new dated entry in `docs/KPI_CHANGELOG.md` with:
   - version number (bump the minor version for a definition change,
     the patch version for a documentation-only change);
   - date (YYYY-MM-DD);
   - the KPI(s) affected, the old definition, the new definition, and
     the reason for the change;
   - whether historical values are restated or the change applies
     only from that date.
2. The matching change in `sql/01_kpi_datasets.sql` (and
   `sql/02_kpi_queries.sql` if it is affected).
3. The matching change in the README KPI definitions table.
4. Updated expected values in `tests/test_kpi_reconciliation.py` if the
   verified results change — with the new values shown by running the
   SQL and the Python check on the same data, not typed in by hand.

No pull request that changes a KPI definition without a dated change
log entry will be accepted.

## No real data or secrets

- Never commit real sales, customer, or employer data. Only the
  synthetic sample in `data/sample_sales.csv` belongs in this repo.
- Never commit credentials, connection strings, API keys, tokens, or
  passwords — not in code, SQL, comments, or screenshots. Use
  environment variables or your database tool's own credential store
  for connections.
- Never commit Power BI (`.pbix`) or Tableau (`.twbx`, `.tde`,
  `.hyper`) binary files. The SQL views are the source of truth;
  the connection steps live in `powerbi-tableau/README.md`.
- Do not add personal data about anyone, including the author, beyond
  what is already public in this repository.

## Style

- SQL: uppercase keywords, one KPI per query block, and a comment
  naming the KPI definition each query implements.
- Python: standard library only — no third-party packages. Python is
  a learning / research tool in this project only, used to
  independently re-compute the KPIs as a reproducibility check. It is
  not claimed as work experience; keep that label wherever Python is
  described.
- Documentation: keep the README recruiter-readable and the verified
  numbers exact. Do not invent employers, metrics, certifications,
  or results.
