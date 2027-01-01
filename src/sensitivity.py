"""Phase 8, step 4: does the answer change if our assumptions are wrong? (REQ-08)"""
import numpy as np
import pandas as pd

from features import DATABASE
from plans import DIALS, groups_for, learn_dials, load_products, play, rules, settings
from race import load_year_2, run_race

RESULTS = DATABASE.parents[2] / "results"
TARGET = rules["target_fill_rate"]
START = rules["practice_first_week"] - 1

products, year_1 = load_products()
year_2, _ = load_year_2(products)


def usual_misses(weeks_to_last):
    """Same sum as usual_miss.py, for any delivery time."""
    misses, needs = [], []
    for row in year_1:
        history = row[~np.isnan(row)]
        gaps = [history[now:now + weeks_to_last].sum() - history[now - 13:now].mean() * weeks_to_last
                for now in range(13, len(history) - weeks_to_last + 1)]
        misses.append(np.sqrt(np.mean(np.square(gaps))) if len(gaps) >= 8 else np.nan)
        needs.append(history[-13:].mean() * weeks_to_last)
    misses, needs = np.array(misses), np.array(needs)
    jumpy = products["box"].str.endswith("Z").to_numpy() & ~np.isnan(misses) & (needs > 0)
    typical = np.median(misses[jumpy] / needs[jumpy])
    return np.where(np.isnan(misses), typical * needs, misses)


def try_all_dials(chosen, past, wanted):
    """Play once with every dial setting."""
    results = [play(chosen, past, wanted, np.full(len(chosen), d)) for d in DIALS]
    return (np.array([r["sold"] for r in results]),
            np.array([r["holding_cost"] + r["order_cost"] for r in results]))


def practise(target):
    """Learn the dials again on weeks 27 to 52 of year 1."""
    old_enough = ~np.isnan(year_1[:, START - 1])
    chosen, known = products[old_enough].reset_index(drop=True), year_1[old_enough]
    past, wanted = known[:, :START], known[:, START:]
    sold, cost = try_all_dials(chosen, past, wanted)
    return {plan: learn_dials(groups, sold, cost, wanted.sum(), target)
            for plan, groups in groups_for(chosen).items()}


scenarios = [("Our assumptions", None, 1.0, TARGET)]
for key, label in [("lead_time_weeks", "Delivery time"), ("unit_cost_share", "Unit cost"),
                   ("order_cost_gbp", "Order cost"), ("holding_rate_per_year", "Holding rate")]:
    scenarios += [(f"{label} x {factor}", key, factor, TARGET) for factor in (0.5, 1.5)]
scenarios += [("Serve 90%", None, 1.0, 0.90), ("Serve 98%", None, 1.0, 0.98)]

original, all_rows = dict(settings), []
print("Cost compared with One dial      ABC   ABC-XYZ   K-Means   Cost-based   Cheapest")
for name, key, factor, target in scenarios:
    settings.update(original)
    if key:
        settings[key] = type(original[key])(original[key] * factor)
    products["usual_miss"] = usual_misses(settings["lead_time_weeks"] + settings["review_weeks"])

    table = run_race(products, year_1, year_2, practise(target), target).set_index("plan")
    if name == "Our assumptions":
        saved = pd.read_csv(RESULTS / "race.csv").set_index("plan")
        assert np.allclose(table["total"], saved["total"], rtol=1e-3), "This does not match the race!"
    assert table["fill_rate"].max() - table["fill_rate"].min() <= rules["max_gap"], name

    change = table["total"] / table.loc["One dial", "total"] - 1
    order = table["total"].sort_values()
    draw = order.iloc[1] / order.iloc[0] - 1 <= rules["draw_if_within"]
    cheapest = f"{order.index[0]} / {order.index[1]} (draw)" if draw else order.index[0]
    print(f"{name:<26}{change['ABC']:>+10.1%}{change['ABC-XYZ']:>+10.1%}{change['K-Means']:>+10.1%}"
          f"{change['Cost-based']:>+13.1%}   {cheapest}", flush=True)
    all_rows.append(table.reset_index().assign(scenario=name))

pd.concat(all_rows).to_csv(RESULTS / "sensitivity.csv", index=False)
print("\nREQ-08 passed: all 4 assumptions tested at half and one and a half times.")

# Why did ABC-XYZ lose? Let it cheat once and learn its dials from year 2 itself.
settings.update(original)
products["usual_miss"] = usual_misses(settings["lead_time_weeks"] + settings["review_weeks"])
sold, cost = try_all_dials(products, year_1, year_2)
cheat = {plan: learn_dials(groups, sold, cost, year_2.sum(), TARGET)
         for plan, groups in groups_for(products).items()}
table = run_race(products, year_1, year_2, cheat, TARGET).set_index("plan")
change = table["total"] / table.loc["One dial", "total"] - 1
print(f"\nIf the plans could see the exam answers: ABC {change['ABC']:+.1%}, "
      f"ABC-XYZ {change['ABC-XYZ']:+.1%}, K-Means {change['K-Means']:+.1%} compared with One dial")