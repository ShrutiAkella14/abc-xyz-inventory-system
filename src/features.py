"""The facts the computer may use to sort products. Year 1 only (REQ-02)."""
from pathlib import Path

import duckdb
import numpy as np
from sklearn.preprocessing import StandardScaler

DATABASE = Path(__file__).resolve().parents[1] / "data" / "processed" / "inventory.duckdb"


def load_features():
    """Return the products and a table of three facts, all on the same scale."""
    with duckdb.connect(str(DATABASE), read_only=True) as db:
        products = db.execute(
            """SELECT stock_code, name, year_value, average_week, cv, abc, xyz
               FROM product_letters
               WHERE weeks_of_history >= 13
               ORDER BY stock_code"""
        ).df()

    facts = np.column_stack([
        np.log10(products["year_value"]),     # how much money
        np.log10(products["average_week"]),   # how many items
        np.log10(products["cv"]),             # how jumpy
    ])
    return products, StandardScaler().fit_transform(facts)