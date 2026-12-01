#!/usr/bin/env python3
"""
KPI reconciliation tests — business-intelligence-kpi-reporting.

Standard library only. Recomputes the KPIs from data/sample_sales.csv
and checks them against the verified results, and checks that the
output of analysis/kpi_analysis.py matches the same values.

Run:
    python3 tests/test_kpi_reconciliation.py
or, if pytest is installed:
    python3 -m pytest tests/ -v

Prints PASS/FAIL and exits non-zero on failure.

NOTE ON PYTHON: Python is used here only as a learning / research
tool to re-compute the KPIs, in the same way a PhD student might use
a script to re-check a table. It is NOT claimed as work experience.
"""

import csv
import subprocess
import sys
import unittest
from collections import defaultdict
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_FILE = PROJECT_ROOT / "data" / "sample_sales.csv"
ANALYSIS_SCRIPT = PROJECT_ROOT / "analysis" / "kpi_analysis.py"

# Verified results (see README.md and docs/KPI_CHANGELOG.md, v1.0, 2026-11-30).
EXPECTED = {
    "orders": 24,
    "units": 125,
    "total_revenue": 9430.76,
    "avg_order_value": 392.95,
    "discount_rate": 0.0266,
    "revenue_2026_01": 5053.88,
    "revenue_2026_02": 4376.88,
    "mom_change": -0.134,
}
TOLERANCE = 0.01  # rounding tolerance for money / rate comparisons


def compute_kpis():
    """Recompute the KPIs from the sample CSV, independently of the
    analysis script (same definitions as sql/01_kpi_datasets.sql)."""
    rows = []
    with open(DATA_FILE, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            qty = int(r["quantity"])
            price = float(r["unit_price"])
            disc = float(r["discount_pct"])
            rows.append({
                "order_id": r["order_id"],
                "quantity": qty,
                "revenue": round(qty * price * (1 - disc), 2),
                "gross": round(qty * price, 2),
                "month": r["order_date"][:7],
            })

    orders = len({r["order_id"] for r in rows})
    units = sum(r["quantity"] for r in rows)
    total_revenue = round(sum(r["revenue"] for r in rows), 2)
    total_gross = round(sum(r["gross"] for r in rows), 2)
    aov = round(total_revenue / orders, 2) if orders else None
    discount_rate = round(1 - total_revenue / total_gross, 4) if total_gross else None

    by_month = defaultdict(float)
    for r in rows:
        by_month[r["month"]] += r["revenue"]
    jan = round(by_month.get("2026-01", 0.0), 2)
    feb = round(by_month.get("2026-02", 0.0), 2)
    mom = round((feb - jan) / jan, 4) if jan else None

    return {
        "orders": orders,
        "units": units,
        "total_revenue": total_revenue,
        "avg_order_value": aov,
        "discount_rate": discount_rate,
        "revenue_2026_01": jan,
        "revenue_2026_02": feb,
        "mom_change": mom,
        "data_rows": len(rows),
    }


def run_analysis_script():
    """Run analysis/kpi_analysis.py and return its stdout."""
    result = subprocess.run(
        [sys.executable, str(ANALYSIS_SCRIPT)],
        capture_output=True, text=True, cwd=str(PROJECT_ROOT),
    )
    if result.returncode != 0:
        raise AssertionError(
            f"analysis/kpi_analysis.py exited {result.returncode}: "
            f"{result.stderr.strip()}"
        )
    return result.stdout


class TestKpiReconciliation(unittest.TestCase):
    def test_csv_row_count(self):
        kpis = compute_kpis()
        self.assertEqual(kpis["data_rows"], 24, "expected 24 data rows in the CSV")

    def test_orders_units_revenue(self):
        kpis = compute_kpis()
        self.assertEqual(kpis["orders"], EXPECTED["orders"])
        self.assertEqual(kpis["units"], EXPECTED["units"])
        self.assertAlmostEqual(kpis["total_revenue"], EXPECTED["total_revenue"],
                               delta=TOLERANCE)

    def test_aov_and_discount_rate(self):
        kpis = compute_kpis()
        self.assertAlmostEqual(kpis["avg_order_value"], EXPECTED["avg_order_value"],
                               delta=TOLERANCE)
        self.assertAlmostEqual(kpis["discount_rate"], EXPECTED["discount_rate"],
                               delta=TOLERANCE)

    def test_monthly_revenue_and_mom(self):
        kpis = compute_kpis()
        self.assertAlmostEqual(kpis["revenue_2026_01"], EXPECTED["revenue_2026_01"],
                               delta=TOLERANCE)
        self.assertAlmostEqual(kpis["revenue_2026_02"], EXPECTED["revenue_2026_02"],
                               delta=TOLERANCE)
        self.assertAlmostEqual(kpis["mom_change"], EXPECTED["mom_change"],
                               delta=TOLERANCE)

    def test_analysis_script_output_matches(self):
        """analysis/kpi_analysis.py must print the same verified values."""
        output = run_analysis_script()
        kpis = compute_kpis()
        expected_lines = [
            f"orders: {kpis['orders']}",
            f"units: {kpis['units']}",
            f"total_revenue: {kpis['total_revenue']}",
            f"avg_order_value: {kpis['avg_order_value']}",
            f"discount_rate: {kpis['discount_rate']}",
            "2026-01: revenue=5053.88 mom_change=None",
            "2026-02: revenue=4376.88 mom_change=-0.134",
        ]
        for line in expected_lines:
            self.assertIn(line, output, f"missing from analysis output: {line!r}")


if __name__ == "__main__":
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(TestKpiReconciliation)
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    print()
    if result.wasSuccessful():
        print("PASS: all KPI reconciliation checks passed.")
        sys.exit(0)
    print("FAIL: KPI reconciliation checks failed — see failures above.")
    sys.exit(1)
