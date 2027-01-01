"""Phase 8, step 3: the race on year 2."""
import json

import duckdb
import numpy as np
import pandas as pd

from features import DATABASE
from plans import CONFIG, cost_based_dial, groups_for, load_products, play, rules

WEEKS = 52


def load_year_2(products):
    """What customers bought each week, from 1 December 2010."""
    with duckdb.connect(str(DATABASE), read_only=True) as db:
        sales = db.execute(
            """SELECT stock_code,
                      CAST(FLOOR(DATE_DIFF('day', DATE '2010-12-01', CAST(invoice_date AS DATE)) / 7) AS INTEGER) AS week,
                      SUM(quantity) AS items, SUM(quantity * price) AS money
               FROM clean_sales WHERE invoice_date >= '2010-12-01' GROUP BY ALL"""
        ).df()
    sales = sales[sales["week"] < WEEKS]
    known = sales["stock_code"].isin(products["stock_code"])
    left_out = (sales.loc[~known, "stock_code"].nunique(),
                sales.loc[~known, "items"].sum() / sales["items"].sum(),
                sales.loc[~known, "money"].sum() / sales["money"].sum())
    table = sales[known].pivot(index="stock_code", columns="week", values="items")
    table = table.reindex(index=products["stock_code"], columns=range(WEEKS)).fillna(0)
    return table.to_numpy(dtype=float), left_out


def fill_rate(result):
    return result["sold"].sum() / result["wanted"].sum()


def tune(products, past, wanted, make_dial, low, high, target):
    """Turn one knob until the plan serves exactly the target."""
    for _ in range(40):
        middle = (low + high) / 2
        if fill_rate(play(products, past, wanted, make_dial(middle))) >= target:
            high = middle
        else:
            low = middle
    return play(products, past, wanted, make_dial(high)), high


def run_race(products, past, wanted, learned, target):
    """Bring all five plans to the same fill rate and add up their costs."""
    everyone = learned["One dial"]["all"]
    price = products["price"].to_numpy()
    rows = []
    for plan, groups in groups_for(products).items():
        dials = np.array([learned[plan].get(g, everyone) for g in groups])
        result, knob = tune(products, past, wanted,
                            lambda shift, d=dials: np.maximum(0, d + shift), -10, 30, target)
        rows.append((plan, result, knob))
    result, knob = tune(products, past, wanted,
                        lambda k: cost_based_dial(products, 10.0 ** k), -4, 6, target)
    rows.append(("Cost-based", result, knob))

    return pd.DataFrame([{
        "plan": plan,
        "fill_rate": fill_rate(r),
        "keeping": r["holding_cost"].sum(),
        "ordering": r["order_cost"].sum(),
        "total": r["holding_cost"].sum() + r["order_cost"].sum(),
        "missed_sales": ((r["wanted"] - r["sold"]) * price).sum(),
        "knob": knob,
    } for plan, r, knob in rows])


if __name__ == "__main__":
    learned = json.loads((CONFIG / "learned_dials.json").read_text(encoding="utf-8"))
    products, past = load_products()
    wanted, left_out = load_year_2(products)

    print(f"Products in the race: {len(products):,}   Items wanted: {wanted.sum():,.0f}")
    print(f"Left out, because they are new in year 2: {left_out[0]:,} products, "
          f"{left_out[1]:.1%} of items, {left_out[2]:.1%} of money\n")

    table = run_race(products, past, wanted, learned, rules["target_fill_rate"])
    base = table.loc[table["plan"] == "One dial", "total"].iloc[0]
    print("Plan         Fill rate    Keeping   Ordering      TOTAL   vs One dial   Missed sales")
    for r in table.sort_values("total").itertuples():
        print(f"{r.plan:<12}{r.fill_rate:>10.2%}{r.keeping:>11,.0f}{r.ordering:>11,.0f}{r.total:>11,.0f}"
              f"{r.total / base - 1:>+13.1%}{r.missed_sales:>15,.0f}")

    gap = table["fill_rate"].max() - table["fill_rate"].min()
    assert gap <= rules["max_gap"], "REQ-07 FAILED: the plans did not run the same distance!"
    print(f"\nREQ-07 passed: fill rates are within {gap * 100:.2f} points of each other.")

    results = DATABASE.parents[2] / "results"
    results.mkdir(exist_ok=True)
    table.to_csv(results / "race.csv", index=False)
    print("Saved results/race.csv   (all costs are simulated, in pounds)")