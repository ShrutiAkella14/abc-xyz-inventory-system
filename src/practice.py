"""Phase 8, step 2: the plans practise on weeks 27 to 52 of year 1."""
import json

import numpy as np

from plans import CONFIG, DIALS, groups_for, learn_dials, load_products, play, rules

products, year_1 = load_products()
start = rules["practice_first_week"] - 1
old_enough = ~np.isnan(year_1[:, start - 1])  # on sale before the practice starts
products, year_1 = products[old_enough].reset_index(drop=True), year_1[old_enough]
past, wanted = year_1[:, :start], year_1[:, start:]
print(f"Products in the practice: {len(products):,}")

# Try every dial on every product once.
results = [play(products, past, wanted, np.full(len(products), d)) for d in DIALS]
sold = np.array([r["sold"] for r in results])
cost = np.array([r["holding_cost"] + r["order_cost"] for r in results])

print("\nOne dial for everything:")
for d in (0, 1, 2, 3, 5, 10):
    i = int(np.argmin(abs(DIALS - d)))
    print(f"    dial {d:>2}: fill rate {sold[i].sum() / wanted.sum():.1%}, cost £{cost[i].sum():,.0f}")

learned = {}
for plan, groups in groups_for(products).items():
    learned[plan] = learn_dials(groups, sold, cost, wanted.sum(), rules["target_fill_rate"])
    rows = [int(np.argmin(abs(DIALS - learned[plan][g]))) for g in groups]
    column = np.arange(len(products))
    print(f"\n{plan}: practice fill rate {sold[rows, column].sum() / wanted.sum():.1%}, "
          f"cost £{cost[rows, column].sum():,.0f}")
    print("    dials:", "  ".join(f"{g}={d}" for g, d in learned[plan].items()))

(CONFIG / "learned_dials.json").write_text(json.dumps(learned, indent=2), encoding="utf-8")
print("\nSaved the dials in config/learned_dials.json")