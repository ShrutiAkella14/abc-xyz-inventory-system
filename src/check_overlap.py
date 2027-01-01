"""Step 3: are the sales from 1 to 9 December 2010 written in both tabs?"""
from pathlib import Path

import duckdb

DATABASE = Path(__file__).resolve().parents[1] / "data" / "processed" / "inventory.duckdb"

# Everything about a sale, except our own name tags (tab and row number).
COLUMNS = "invoice, stock_code, description, quantity, invoice_date, price, customer_id, country"
SHARED_DAYS = "invoice_date >= '2010-12-01' AND invoice_date < '2010-12-10'"

TAB_1 = f"SELECT {COLUMNS} FROM raw_sales WHERE source_tab = 'Year 2009-2010' AND {SHARED_DAYS}"
TAB_2 = f"SELECT {COLUMNS} FROM raw_sales WHERE source_tab = 'Year 2010-2011' AND {SHARED_DAYS}"


def count(db, query):
    return db.execute(f"SELECT COUNT(*) FROM ({query})").fetchone()[0]


with duckdb.connect(str(DATABASE), read_only=True) as db:
    print(f"Rows in tab 1 for these days: {count(db, TAB_1):,}")
    print(f"Rows in tab 2 for these days: {count(db, TAB_2):,}")
    print(f"Rows that are in both tabs:   {count(db, f'{TAB_1} INTERSECT ALL {TAB_2}'):,}")
    print(f"Only in tab 1:                {count(db, f'{TAB_1} EXCEPT ALL {TAB_2}'):,}")
    print(f"Only in tab 2:                {count(db, f'{TAB_2} EXCEPT ALL {TAB_1}'):,}")