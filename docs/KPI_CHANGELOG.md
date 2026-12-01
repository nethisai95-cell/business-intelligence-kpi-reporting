# KPI Change Log

Every change to a KPI definition in this project is recorded here,
with a date, so that a number reported last month can always be
traced back to the definition that produced it. See
`CONTRIBUTING.md` for the process: no KPI definition change is
accepted without a dated entry here.

## v1.0 — 2026-11-30 (initial definitions)

Initial release of the KPI definitions, as implemented in
`sql/01_kpi_datasets.sql` and `sql/02_kpi_queries.sql` and
independently re-computed by `analysis/kpi_analysis.py`.

| KPI | Definition |
|-----|-----------|
| Total revenue | `SUM(quantity * unit_price * (1 - discount_pct))` |
| Orders | `COUNT(DISTINCT order_id)` |
| Units sold | `SUM(quantity)` |
| Average order value (AOV) | Total revenue / orders |
| Discount rate | `1 - (revenue / SUM(quantity * unit_price))`, reported only when gross sales are greater than zero |
| Revenue by region / channel / category | Total revenue grouped by that dimension, with orders and units shown alongside |
| Month-over-month revenue change | (This month revenue − last month revenue) / last month revenue |

Verified results on the sample data (`data/sample_sales.csv`,
24 sales lines, Jan–Feb 2026):

- Orders: 24
- Units sold: 125
- Total revenue: $9,430.76
- Average order value: $392.95
- Discount rate: 0.0266
- Revenue Jan 2026: $5,053.88
- Revenue Feb 2026: $4,376.88
- Month-over-month revenue change (Feb vs Jan): −0.134

## Template for future changes

Copy the block below for each new version. Bump the minor version
for a definition change and the patch version for a documentation-only
change.

```markdown
## vX.Y — YYYY-MM-DD

### Changed
- <KPI name>: old definition → new definition. Reason: <why>.
- <KPI name>: old definition → new definition. Reason: <why>.

### Added
- <new KPI, with its definition>.

### Removed
- <KPI removed, and why>.

### Historical values
- Restated / not restated: <whether values computed under the old
  definition are recomputed, and from which date the new definition
  applies>.

### Verified results after the change
- <recomputed values, from running the SQL and the Python check on
  the same data>
```
