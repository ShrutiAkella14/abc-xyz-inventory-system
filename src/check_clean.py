"""Step 6: look at the clean data before we trust it."""
from pathlib import Path

import duckdb

DATABASE = Path(__file__).resolve().parents[1] / "data" / "processed" / "inventory.duckdb"
REAL_PRODUCT = "regexp_matches(stock_code, '^([0-9]{5}|DCGS|PADS$|SP1002$)')"


def one(db, query):
    return db.execute(query).fetchone()[0] or 0


with duckdb.connect(str(DATABASE), read_only=True) as db:
    print("1. Five biggest sales left in the clean data")
    for row in db.execute(
        """SELECT invoice, invoice_date, stock_code, description, quantity, price
           FROM clean_sales ORDER BY quantity DESC, invoice, source_row LIMIT 5"""
    ).fetchall():
        print("    ", row[0], row[1], row[2], row[3], f"quantity {row[4]:,}", f"price {row[5]}")

    sold = one(db, "SELECT SUM(quantity) FROM clean_sales")
    cancelled = one(db, f"""SELECT -SUM(quantity) FROM rejected_sales
                            WHERE reject_reason = 'Cancellation' AND {REAL_PRODUCT}""")
    removed = one(db, """SELECT SUM(quantity) FROM rejected_sales
                         WHERE reject_reason = 'Sale was cancelled later'""")
    left = cancelled - removed
    print("\n2. Cancelled items")
    print(f"    Items cancelled:                 {cancelled:>12,}")
    print(f"    Sales we found and removed:      {removed:>12,}")
    print(f"    Cancelled but still counted:     {left:>12,}")
    print(f"    Share of all items in clean data: {left / sold:.2%}")

    print("\n3. The two years")
    for row in db.execute(
        """SELECT CASE WHEN invoice_date < '2010-12-01' THEN 'Year 1' ELSE 'Year 2' END AS year,
                  COUNT(*), COUNT(DISTINCT stock_code), SUM(quantity),
                  MIN(invoice_date)::DATE, MAX(invoice_date)::DATE
           FROM clean_sales GROUP BY year ORDER BY year"""
    ).fetchall():
        print(f"    {row[0]}: {row[1]:,} rows, {row[2]:,} products, {row[3]:,} items, {row[4]} to {row[5]}")

    new = one(db, """SELECT COUNT(*) FROM (
                       SELECT stock_code FROM clean_sales WHERE invoice_date >= '2010-12-01'
                       EXCEPT
                       SELECT stock_code FROM clean_sales WHERE invoice_date < '2010-12-01')""")
    print(f"    Products sold in year 2 but never in year 1: {new:,}")

    bad = one(db, """SELECT COUNT(*) FROM clean_sales
                     WHERE quantity IS NULL OR quantity <= 0 OR price IS NULL OR price <= 0
                        OR stock_code IS NULL OR invoice_date IS NULL""")
    print(f"\n4. Bad rows left in the clean data: {bad:,}")
    assert bad == 0, "Some bad rows slipped through!"