"""Step 4: list the codes that do not look like normal products."""
from pathlib import Path

import duckdb

DATABASE = Path(__file__).resolve().parents[1] / "data" / "processed" / "inventory.duckdb"

with duckdb.connect(str(DATABASE), read_only=True) as db:
    rows = db.execute(
        """
        SELECT UPPER(TRIM(stock_code)) AS code,
               COUNT(*)                AS times_used,
               MODE(description)       AS usual_name
        FROM raw_sales
        WHERE NOT regexp_matches(stock_code, '^[0-9]{5}')
        GROUP BY code
        ORDER BY times_used DESC, code
        """
    ).fetchall()

    print(f"Different codes found: {len(rows)}\n")
    for code, times_used, usual_name in rows:
        print(f"{code:<15}{times_used:>7,}   {usual_name}")

    no_name = db.execute(
        "SELECT COUNT(*), COUNT(*) FILTER (WHERE price = 0) FROM raw_sales WHERE description IS NULL"
    ).fetchone()
    print(f"\nRows with no product name: {no_name[0]:,}, of which price is 0: {no_name[1]:,}")