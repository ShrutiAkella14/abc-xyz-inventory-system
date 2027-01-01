"""Step 1: copy the raw Excel file into a DuckDB database, unchanged."""
from pathlib import Path

import duckdb
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
EXCEL_FILE = ROOT / "data" / "raw" / "online_retail_II.xlsx"
DATABASE = ROOT / "data" / "processed" / "inventory.duckdb"

# Read both tabs. Codes are read as text, because some contain letters.
tabs = pd.read_excel(
    EXCEL_FILE,
    sheet_name=None,
    dtype={"Invoice": str, "StockCode": str, "Description": str},
)

# Remember which tab and which Excel row every sale came from.
for tab_name, table in tabs.items():
    table["source_tab"] = tab_name
    table["source_row"] = range(2, len(table) + 2)
    print(f"{tab_name}: {len(table):,} rows")

raw_sales = pd.concat(tabs.values(), ignore_index=True)
raw_sales = raw_sales.rename(columns={
    "Invoice": "invoice",
    "StockCode": "stock_code",
    "Description": "description",
    "Quantity": "quantity",
    "InvoiceDate": "invoice_date",
    "Price": "price",
    "Customer ID": "customer_id",
    "Country": "country",
})

# Save everything as one table in the database.
with duckdb.connect(str(DATABASE)) as db:
    db.execute("CREATE OR REPLACE TABLE raw_sales AS SELECT * FROM raw_sales")
    saved = db.execute("SELECT COUNT(*) FROM raw_sales").fetchone()[0]

print(f"Rows read:  {len(raw_sales):,}")
print(f"Rows saved: {saved:,}")
assert saved == len(raw_sales), "Some rows were lost while saving!"
print("OK: nothing was lost.")