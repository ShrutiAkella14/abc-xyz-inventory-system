"""Phase 7, step 2: how far off are our guesses over the weeks we must last?"""
import duckdb
import numpy as np
import pandas as pd
import yaml

from features import DATABASE

AVERAGE_WEEKS = 13  # the winner of Phase 6
MIN_CHECKS = 8      # fewer checks than this: not enough to trust

settings = yaml.safe_load(
    (DATABASE.parents[2] / "config" / "assumptions.yaml").read_text(encoding="utf-8"))
weeks_to_last = settings["lead_time_weeks"] + settings["review_weeks"]

with duckdb.connect(str(DATABASE), read_only=True) as db:
    weekly = db.execute("SELECT stock_code, week, items FROM weekly_sales").df()
    names = db.execute("SELECT stock_code, name, xyz FROM product_letters").df().set_index("stock_code")

table = weekly.pivot(index="stock_code", columns="week", values="items").sort_index()
rows = []
for code, items in zip(table.index, table.to_numpy(dtype=float)):
    history = items[np.flatnonzero(items)[0]:]  # start at the first sale
    misses = []
    for now in range(AVERAGE_WEEKS, len(history) - weeks_to_last + 1):
        guess = history[now - AVERAGE_WEEKS:now].mean() * weeks_to_last
        really_sold = history[now:now + weeks_to_last].sum()
        misses.append(really_sold - guess)
    rows.append({
        "stock_code": code,
        "guess_per_week": history[-AVERAGE_WEEKS:].mean(),
        "checks": len(misses),
        "usual_miss": np.sqrt(np.mean(np.square(misses))) if len(misses) >= MIN_CHECKS else np.nan,
    })

result = pd.DataFrame(rows).set_index("stock_code").join(names)

# New products have too few checks, so borrow the typical miss of jumpy products.
need = result["guess_per_week"] * weeks_to_last
jumpy = (result["xyz"] == "Z") & result["usual_miss"].notna() & (need > 0)
typical = float((result["usual_miss"] / need)[jumpy].median())
new = result["usual_miss"].isna()
result.loc[new, "usual_miss"] = typical * need[new]

with duckdb.connect(str(DATABASE)) as db:
    db.register("result", result.reset_index()[["stock_code", "guess_per_week", "usual_miss", "checks"]])
    db.execute("CREATE OR REPLACE TABLE product_misses AS SELECT * FROM result ORDER BY stock_code")

print(f"Weeks the stock must last: {weeks_to_last}")
print(f"Products: {len(result):,}   New, using a borrowed miss: {new.sum():,}")
print(f"Products with a guess of 0 a week: {(result['guess_per_week'] == 0).sum():,}\n")
print(f"Guess a week   Guess for {weeks_to_last} weeks   Usual miss   Product")
for code in ("22423", "85123A", "21871"):
    if code in result.index:
        r = result.loc[code]
        print(f"{r['guess_per_week']:>12.1f}{r['guess_per_week'] * weeks_to_last:>20.1f}"
              f"{r['usual_miss']:>13.1f}   {r['name']}")
assert result["usual_miss"].notna().all(), "A product has no usual miss!"