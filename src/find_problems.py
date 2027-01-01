"""Step 2: count the rows that look wrong. This changes nothing."""
from pathlib import Path

import duckdb

DATABASE = Path(__file__).resolve().parents[1] / "data" / "processed" / "inventory.duckdb"

# Each check has a name and a rule, written in SQL.
CHECKS = {
    "Cancelled orders": "invoice ILIKE 'C%'",
    "Quantity below zero": "quantity < 0",
    "Price is zero or less": "price <= 0",
    "No product name": "description IS NULL",
    "No customer number": "customer_id IS NULL",
    "Code is not a normal product": "NOT regexp_matches(stock_code, '^[0-9]{5}')",
}

with duckdb.connect(str(DATABASE), read_only=True) as db:
    total = db.execute("SELECT COUNT(*) FROM raw_sales").fetchone()[0]
    print(f"All rows: {total:,}\n")

    for name, rule in CHECKS.items():
        count = db.execute(f"SELECT COUNT(*) FROM raw_sales WHERE {rule}").fetchone()[0]
        print(f"{name}: {count:,} rows ({count / total:.2%})")
        examples = db.execute(
            f"""SELECT invoice, stock_code, description, quantity, price
                FROM raw_sales WHERE {rule}
                ORDER BY source_tab, source_row LIMIT 3"""
        ).fetchall()
        for row in examples:
            print("    ", row)

    first_day, last_day = db.execute(
        "SELECT MIN(invoice_date), MAX(invoice_date) FROM raw_sales"
    ).fetchone()
    print(f"\nFirst sale: {first_day}")
    print(f"Last sale:  {last_day}")

    print("\nDates in each tab:")
    for row in db.execute(
        """SELECT source_tab, MIN(invoice_date), MAX(invoice_date)
           FROM raw_sales GROUP BY source_tab ORDER BY source_tab"""
    ).fetchall():
        print(f"    {row[0]}: {row[1]} to {row[2]}")