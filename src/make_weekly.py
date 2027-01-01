"""Phase 4, step 1: turn year 1 sales into weekly totals, with the zeros added."""
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
DATABASE = ROOT / "data" / "processed" / "inventory.duckdb"
EXAMPLE = "21871"  # SAVE THE PLANET MUG

with duckdb.connect(str(DATABASE)) as db:
    db.execute((ROOT / "sql" / "weekly_sales.sql").read_text(encoding="utf-8"))

    products, rows, zeros, items = db.execute(
        """SELECT COUNT(DISTINCT stock_code), COUNT(*),
                  COUNT(*) FILTER (WHERE items = 0), SUM(items) FROM weekly_sales"""
    ).fetchone()
    expected = db.execute(
        """SELECT SUM(quantity) FROM clean_sales
           WHERE invoice_date >= '2009-12-02' AND invoice_date < '2010-12-01'"""
    ).fetchone()[0]
    example = [r[0] for r in db.execute(
        "SELECT items FROM weekly_sales WHERE stock_code = ? ORDER BY week", [EXAMPLE]
    ).fetchall()]

print(f"Products:             {products:>10,}")
print(f"Rows (products x 52): {rows:>10,}")
print(f"Weeks with zero sold: {zeros:>10,} ({zeros / rows:.1%})")
print(f"Items in weekly table:{items:>10,}")
assert rows == products * 52, "Some product is missing a week!"
assert items == expected, "Some items were lost!"
print("OK: every product has 52 weeks and no items were lost.")

print(f"\nProduct {EXAMPLE}, items sold in weeks 1 to 52:")
for start in range(0, 52, 13):
    print("   ", "".join(f"{n:>6}" for n in example[start:start + 13]))