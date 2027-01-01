"""Step 5: run the cleaning rules and check that no row disappeared (REQ-01)."""
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
DATABASE = ROOT / "data" / "processed" / "inventory.duckdb"
CLEANING_RULES = ROOT / "sql" / "clean_sales.sql"

with duckdb.connect(str(DATABASE)) as db:
    db.execute(CLEANING_RULES.read_text(encoding="utf-8"))
    db.execute((ROOT / "sql" / "match_cancellations.sql").read_text(encoding="utf-8"))
    def count(table):
        return db.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]

    raw, clean, rejected = count("raw_sales"), count("clean_sales"), count("rejected_sales")

    print("Why rows were rejected:")
    for reason, rows in db.execute(
        "SELECT reject_reason, COUNT(*) FROM rejected_sales GROUP BY 1 ORDER BY 2 DESC"
    ).fetchall():
        print(f"    {reason:<28}{rows:>10,}")

print(f"\nRows we started with: {raw:>10,}")
print(f"Rows kept:            {clean:>10,}")
print(f"Rows rejected:        {rejected:>10,}")
assert clean + rejected == raw, "REQ-01 FAILED: some rows disappeared!"
print("REQ-01 passed: kept + rejected = all rows.")