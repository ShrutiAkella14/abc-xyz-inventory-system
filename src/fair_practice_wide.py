"""Extra check, part 2: is the fair practice result real, or made by our own settings?

In fair_practice.py many dials stopped at 10, the highest setting we try. Here the
search goes up to 60. Three versions were chosen before running, and all are reported:
  add       the knob adds the same amount to every dial (as in the main race)
  multiply  the knob multiplies every dial by the same number
  no pile 0 as add, but K-Means gets no separate dial for products too new to sort
Reading rule, set before running: the ABC-XYZ answer holds only if ABC-XYZ costs
over 1% more than One dial in all three versions.
"""
import numpy as np
import pandas as pd

import plans
from fair_practice import START, TARGET, money_until, sort_products
from features import DATABASE
from plans import groups_for, learn_dials, load_products, play, rules
from race import fill_rate, load_year_2, tune

plans.DIALS = np.round(np.concatenate([np.arange(0, 10, 0.1), np.arange(10, 60.01, 0.5)]), 1)
DIALS = plans.DIALS

products, year_1 = load_products()
codes = products["stock_code"].to_numpy()
seen = ~np.isnan(year_1[:, START - 1])
past, wanted = year_1[seen, :START], year_1[seen, START:]
early = sort_products(codes[seen], past, money_until(START, codes[seen]))

# Why are the dials so high? Compare the two usual misses.
now = products.loc[seen, "usual_miss"].to_numpy()
both = (early["usual_miss"] > 0).to_numpy() & (now > 0)
print(f"Full-year usual miss / 26-week usual miss, middle product: "
      f"{np.median(now[both] / early['usual_miss'].to_numpy()[both]):.2f}")
print(f"Items wanted a week: {np.nansum(past) / START:,.0f} in weeks 1 to {START}, "
      f"{wanted.sum() / wanted.shape[1]:,.0f} in weeks {START + 1} to 52")

results = [play(early, past, wanted, np.full(len(early), d)) for d in DIALS]
sold = np.array([r["sold"] for r in results])
cost = np.array([r["holding_cost"] + r["order_cost"] for r in results])
learned = {}
print("\nFair practice, dials up to 60")
for plan, groups in groups_for(early).items():
    learned[plan] = learn_dials(groups, sold, cost, wanted.sum(), TARGET)
    row = [int(np.argmin(abs(DIALS - learned[plan][g]))) for g in groups]
    column = np.arange(len(early))
    print(f"  {plan:<9} fill rate {sold[row, column].sum() / wanted.sum():.1%}   cost £{cost[row, column].sum():,.0f}")
    print("            dials:", "  ".join(f"{g}={d}" for g, d in learned[plan].items()))
    if max(learned[plan].values()) >= DIALS[-1]:
        print("            WARNING: a dial is still at the top of the range")

year_2, _ = load_year_2(products)
rows = []
for version in ("add", "multiply", "no pile 0"):
    for plan, groups in groups_for(products).items():
        known = dict(learned[plan])
        if version == "no pile 0" and plan == "K-Means":
            known.pop("0", None)
        dials = np.array([known.get(g, learned["One dial"]["all"]) for g in groups])
        if version == "multiply":
            result, knob = tune(products, year_1, year_2, lambda k: dials * k, 0, 20, TARGET)
        else:
            result, knob = tune(products, year_1, year_2, lambda k: np.maximum(0, dials + k), -70, 30, TARGET)
        rows.append({"version": version, "plan": plan, "fill_rate": fill_rate(result), "knob": knob,
                     "total": result["holding_cost"].sum() + result["order_cost"].sum()})
table = pd.DataFrame(rows)
assert table["fill_rate"].max() - table["fill_rate"].min() <= rules["max_gap"], "Fill rates differ!"

total = table.pivot(index="version", columns="plan", values="total")
change = total.div(total["One dial"], axis=0) - 1
print("\nRace on year 2: simulated cost compared with One dial")
print("Version          ABC   ABC-XYZ   K-Means")
for version in ("add", "multiply", "no pile 0"):
    r = change.loc[version]
    print(f"{version:<10}{r['ABC']:>+10.1%}{r['ABC-XYZ']:>+10.1%}{r['K-Means']:>+10.1%}")
holds = (change["ABC-XYZ"] > rules["draw_if_within"]).all()
print(f"\nABC-XYZ costs over 1% more than One dial in all three versions: {'YES' if holds else 'NO'}")
table.to_csv(DATABASE.parents[2] / "results" / "fair_practice_wide.csv", index=False)
print("Saved results/fair_practice_wide.csv   (all costs are simulated, in pounds)")
