#!/usr/bin/env python3
"""
Business Intelligence KPI Reporting — reproducibility check.

NOTE ON PYTHON: Python is used here only as a learning / research tool
to re-compute the KPIs from the CSV sample data, in the same way a
PhD student might use a script to re-check a table. It is NOT claimed
as work experience. The KPIs are defined in SQL
(sql/01_kpi_datasets.sql); this script only re-computes them.

Standard library only. No packages to install.

Usage:
    python3 analysis/kpi_analysis.py
Run from the business-intelligence-kpi-reporting folder.
"""

import csv
from collections import defaultdict
from pathlib import Path

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "sample_sales.csv"


def main():
    rows = []
    with open(DATA_FILE, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for r in reader:
            qty = int(r["quantity"])
            price = float(r["unit_price"])
            disc = float(r["discount_pct"])
            revenue = round(qty * price * (1 - disc), 2)
            gross = round(qty * price, 2)
            rows.append({**r, "quantity": qty, "revenue": revenue, "gross": gross})

    orders = len({r["order_id"] for r in rows})
    units = sum(r["quantity"] for r in rows)
    total_revenue = round(sum(r["revenue"] for r in rows), 2)
    total_gross = round(sum(r["gross"] for r in rows), 2)
    aov = round(total_revenue / orders, 2) if orders else None
    discount_rate = round(1 - total_revenue / total_gross, 4) if total_gross else None

    print(f"orders: {orders}")
    print(f"units: {units}")
    print(f"total_revenue: {total_revenue}")
    print(f"avg_order_value: {aov}")
    print(f"discount_rate: {discount_rate}")
    print()

    by_region = defaultdict(lambda: {"orders": set(), "units": 0, "revenue": 0.0})
    for r in rows:
        d = by_region[r["region"]]
        d["orders"].add(r["order_id"])
        d["units"] += r["quantity"]
        d["revenue"] += r["revenue"]
    print("revenue by region:")
    for region in sorted(by_region):
        d = by_region[region]
        print(f"  {region}: orders={len(d['orders'])} units={d['units']} "
              f"revenue={round(d['revenue'], 2)}")
    print()

    by_month = defaultdict(lambda: {"revenue": 0.0})
    for r in rows:
        month = r["order_date"][:7]  # YYYY-MM
        by_month[month]["revenue"] += r["revenue"]
    print("revenue by month:")
    months = sorted(by_month)
    prev = None
    for month in months:
        rev = round(by_month[month]["revenue"], 2)
        if prev is None:
            print(f"  {month}: revenue={rev} mom_change=None")
        else:
            mom = round((rev - prev) / prev, 4) if prev else None
            print(f"  {month}: revenue={rev} mom_change={mom}")
        prev = rev


if __name__ == "__main__":
    main()
