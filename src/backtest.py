"""Phase 6: test every guess on weeks 27 to 52 of year 1 (REQ-05)."""
import duckdb
import numpy as np

from features import DATABASE
from forecasts import METHODS, WARM_UP

FIRST_TEST_WEEK = 27

with duckdb.connect(str(DATABASE), read_only=True) as db:
    weekly = db.execute("SELECT stock_code, week, items FROM weekly_sales").df()
    letters = db.execute("SELECT stock_code, xyz FROM product_letters").df().set_index("stock_code")["xyz"]

table = weekly.pivot(index="stock_code", columns="week", values="items").sort_index()
items = table.to_numpy(dtype=float)
xyz = letters.reindex(table.index).to_numpy()
first = (items > 0).argmax(axis=1)  # position of each product's first sale

# Test a product only after we have watched it for 13 weeks.
position = np.arange(items.shape[1])
test = (position >= FIRST_TEST_WEEK - 1) & (position >= first[:, None] + WARM_UP)
print(f"Products tested: {test.any(axis=1).sum():,}   Guesses per method: {test.sum():,}\n")

print("Method                  WAPE     Bias   |  WAPE: X       Y       Z")
results = {}
for name, method in METHODS.items():
    guess = method(items, first)
    assert not np.isnan(guess[test]).any(), f"{name} is missing some guesses!"
    miss = guess - items
    results[name] = np.abs(miss[test]).sum() / items[test].sum()
    bias = miss[test].sum() / items[test].sum()
    line = f"{name:<20}{results[name]:>8.1%}{bias:>+9.1%}   | "
    for letter in "XYZ":
        part = test & (xyz == letter)[:, None]
        line += f"{np.abs(miss[part]).sum() / items[part].sum():>8.1%}"
    print(line)

winner = min(results, key=results.get)
print(f"\nLowest WAPE: {winner}")
if winner != "Lazy guess":
    print(f"REQ-05 passed: {results[winner]:.1%} is lower than the lazy guess's {results['Lazy guess']:.1%}.")
else:
    print("REQ-05 NOT met: nothing beat the lazy guess.")