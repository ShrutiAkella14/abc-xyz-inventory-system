"""Phase 4, step 3: give every product its ABC and XYZ letters (REQ-03)."""
from pathlib import Path

import duckdb
import yaml

ROOT = Path(__file__).resolve().parents[1]
DATABASE = ROOT / "data" / "processed" / "inventory.duckdb"
settings = yaml.safe_load((ROOT / "config" / "segments.yaml").read_text(encoding="utf-8"))

with duckdb.connect(str(DATABASE)) as db:
    db.execute(
        (ROOT / "sql" / "letters.sql").read_text(encoding="utf-8"),
        {**settings["abc"], **settings["xyz"]},
    )

    products, money = db.execute("SELECT COUNT(*), SUM(year_value) FROM product_numbers").fetchone()
    boxes = {
        (abc, xyz): (n, value)
        for abc, xyz, n, value in db.execute(
            "SELECT abc, xyz, COUNT(*), SUM(year_value) FROM product_letters GROUP BY abc, xyz"
        ).fetchall()
    }
    lettered, missing = db.execute(
        """SELECT COUNT(DISTINCT stock_code),
                  COUNT(*) FILTER (WHERE abc IS NULL OR xyz IS NULL) FROM product_letters"""
    ).fetchone()

print("Number of products in each box (and share of the money)\n")
print("            X steady       Y between        Z jumpy          Total")
for abc in "ABC":
    line, row_n, row_value = f"    {abc} ", 0, 0
    for xyz in "XYZ":
        n, value = boxes.get((abc, xyz), (0, 0))
        row_n, row_value = row_n + n, row_value + value
        line += f"{n:>7,} ({value / money:>5.1%})"
    print(line + f"{row_n:>7,} ({row_value / money:>5.1%})")

assert lettered == products and missing == 0, "REQ-03 FAILED: a product has no letter!"
print(f"\nREQ-03 passed: all {products:,} products have both letters.")