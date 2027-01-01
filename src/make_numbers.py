"""Phase 4, step 2: money and jumpiness for every product."""
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
DATABASE = ROOT / "data" / "processed" / "inventory.duckdb"

with duckdb.connect(str(DATABASE)) as db:
    db.execute((ROOT / "sql" / "product_numbers.sql").read_text(encoding="utf-8"))

    products, total = db.execute("SELECT COUNT(*), SUM(year_value) FROM product_numbers").fetchone()
    print(f"Products: {products:,}   Total sales in year 1: £{total:,.0f}")

    print("\nTop 5 products by money:")
    for name, value, cv in db.execute(
        "SELECT name, year_value, cv FROM product_numbers ORDER BY year_value DESC, stock_code LIMIT 5"
    ).fetchall():
        jumpiness = "none" if cv is None else f"{cv:.2f}"
        print(f"    £{value:>9,.0f}   CV {jumpiness}   {name}")

    mug = db.execute(
        "SELECT average_week, usual_jump, cv FROM product_numbers WHERE stock_code = '21871'"
    ).fetchone()
    print(f"\nSAVE THE PLANET MUG: average {mug[0]:.0f} a week, usual jump {mug[1]:.0f}, CV {mug[2]:.2f}")

    print("\nHow jumpy are the products? (13 or more weeks of history)")
    bands = [(0, 0.5), (0.5, 1), (1, 1.5), (1.5, 2), (2, 3), (3, 99)]
    for low, high in bands:
        n = db.execute(
            "SELECT COUNT(*) FROM product_numbers WHERE weeks_of_history >= 13 AND cv > ? AND cv <= ?",
            [low, high],
        ).fetchone()[0]
        label = f"{low} to {high}" if high < 99 else "above 3"
        print(f"    CV {label:<10}{n:>7,}")

    short = db.execute("SELECT COUNT(*) FROM product_numbers WHERE weeks_of_history < 13").fetchone()[0]
    print(f"    Fewer than 13 weeks of history: {short:,}")