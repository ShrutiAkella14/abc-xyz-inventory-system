"""Extra check: does ABC-XYZ still lose if the practice round cannot see its own answers?

practice.py learns the dials on weeks 27 to 52, but the letters, piles and usual
misses it uses were worked out from all 52 weeks. Here they use weeks 1 to 26 only.
This check was added after year 2 was opened. It does not replace the main result.
"""
import duckdb
import numpy as np
import pandas as pd
import yaml
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

from features import DATABASE
from plans import CONFIG, DIALS, groups_for, learn_dials, load_products, play, rules, settings
from race import load_year_2, run_race

TARGET = rules["target_fill_rate"]
START = rules["practice_first_week"] - 1  # 26: the last week we may know
LAST = settings["lead_time_weeks"] + settings["review_weeks"]
lines = yaml.safe_load((CONFIG / "segments.yaml").read_text(encoding="utf-8"))


def money_until(week, codes):
    """Pounds each product earned from week 1 to this week."""
    with duckdb.connect(str(DATABASE), read_only=True) as db:
        money = db.execute(
            """SELECT stock_code, CAST(SUM(CAST(quantity * price AS DECIMAL(18, 4))) AS DOUBLE) AS money
               FROM clean_sales
               WHERE invoice_date >= DATE '2009-12-02'
                 AND invoice_date < DATE '2009-12-02' + CAST(? AS INTEGER)
               GROUP BY stock_code""", [week * 7]).df()
    return money.set_index("stock_code")["money"].reindex(codes).to_numpy()


def sort_products(codes, items, money):
    """Letters, pile and usual miss, using only the weeks inside items."""
    table = pd.DataFrame({"stock_code": codes, "money": money})
    table["history"] = (~np.isnan(items)).sum(axis=1)
    table["average_week"] = np.nanmean(items, axis=1)
    table["price"] = money / np.nansum(items, axis=1)
    cv = pd.DataFrame(items).std(axis=1).to_numpy() / table["average_week"]

    # ABC: share of the money earned by the bigger products.
    ranked = table.sort_values(["money", "stock_code"], ascending=[False, True])["money"]
    before = ((ranked.cumsum() - ranked) / ranked.sum()).reindex(table.index)
    table["abc"] = np.select([before < lines["abc"]["a_share"], before < lines["abc"]["b_share"]], ["A", "B"], "C")

    # XYZ: how jumpy. Too new means Z.
    xyz = np.select([table["history"] < lines["xyz"]["min_weeks"], cv <= lines["xyz"]["x_max_cv"],
                     cv <= lines["xyz"]["y_max_cv"]], ["Z", "X", "Y"], "Z")
    table["box"] = table["abc"] + xyz

    # K-Means piles: 1 earns the most, 0 is too new to sort.
    old = table["history"] >= 13
    facts = np.log10(np.column_stack([table["money"], table["average_week"], cv])[old])
    pile = KMeans(n_clusters=3, n_init=20, random_state=0).fit_predict(StandardScaler().fit_transform(facts))
    order = table.loc[old, "money"].groupby(pile).median().sort_values(ascending=False).index
    table["pile"] = 0
    table.loc[old, "pile"] = [list(order).index(p) + 1 for p in pile]

    # Usual miss: the same sum as usual_miss.py.
    misses, needs = [], []
    for row in items:
        past = row[~np.isnan(row)]
        gaps = [past[now:now + LAST].sum() - past[now - 13:now].mean() * LAST
                for now in range(13, len(past) - LAST + 1)]
        misses.append(np.sqrt(np.mean(np.square(gaps))) if len(gaps) >= 8 else np.nan)
        needs.append(past[-13:].mean() * LAST)
    misses, needs = np.array(misses), np.array(needs)
    jumpy = (xyz == "Z") & ~np.isnan(misses) & (needs > 0)
    typical = np.median(misses[jumpy] / needs[jumpy])
    table["borrowed"] = np.isnan(misses)
    table["usual_miss"] = np.where(np.isnan(misses), typical * needs, misses)
    return table


if __name__ == "__main__":
    products, year_1 = load_products()
    codes = products["stock_code"].to_numpy()

    # Safety check: with all 52 weeks, this file must give the same answers as before.
    full = sort_products(codes, year_1, money_until(52, codes))
    for column in ("abc", "box", "pile"):
        assert (full[column] == products[column]).all(), f"{column} does not match the old scripts!"
    assert np.allclose(full["usual_miss"], products["usual_miss"]), "usual_miss does not match!"
    print("Check passed: with 52 weeks, the letters, piles and misses match the old scripts.")

    # The fair practice: only weeks 1 to 26 are known.
    seen = ~np.isnan(year_1[:, START - 1])
    past, wanted = year_1[seen, :START], year_1[seen, START:]
    early = sort_products(codes[seen], past, money_until(START, codes[seen]))
    now = products[seen].reset_index(drop=True)
    print(f"\nProducts in the practice: {len(early):,}")
    print(f"Different box when only 26 weeks are known: {(early['box'] != now['box']).mean():.1%}")
    print(f"Products that borrow a usual miss: {early['borrowed'].sum():,}")

    results = [play(early, past, wanted, np.full(len(early), d)) for d in DIALS]
    sold = np.array([r["sold"] for r in results])
    cost = np.array([r["holding_cost"] + r["order_cost"] for r in results])

    learned = {}
    print("\nFair practice (year 1, weeks 27 to 52)")
    for plan, groups in groups_for(early).items():
        learned[plan] = learn_dials(groups, sold, cost, wanted.sum(), TARGET)
        row = [int(np.argmin(abs(DIALS - learned[plan][g]))) for g in groups]
        column = np.arange(len(early))
        print(f"  {plan:<9} fill rate {sold[row, column].sum() / wanted.sum():.1%}   "
              f"cost £{cost[row, column].sum():,.0f}")
        print("            dials:", "  ".join(f"{g}={d}" for g, d in learned[plan].items()))

    # Race on year 2. By then all of year 1 is known, so the normal letters are used.
    year_2, _ = load_year_2(products)
    table = run_race(products, year_1, year_2, learned, TARGET).set_index("plan")
    assert table["fill_rate"].max() - table["fill_rate"].min() <= rules["max_gap"], "Fill rates differ!"
    old = pd.read_csv(DATABASE.parents[2] / "results" / "race.csv").set_index("plan")
    print("\nRace on year 2, compared with One dial")
    print("Plan         Fill rate   Simulated cost   Fair practice   Main result")
    for plan, r in table.iterrows():
        print(f"{plan:<12}{r['fill_rate']:>10.2%}{r['total']:>17,.0f}"
              f"{r['total'] / table.loc['One dial', 'total'] - 1:>+16.1%}"
              f"{old.loc[plan, 'total'] / old.loc['One dial', 'total'] - 1:>+14.1%}")
    table.to_csv(DATABASE.parents[2] / "results" / "fair_practice.csv")
    print("\nSaved results/fair_practice.csv   (all costs are simulated, in pounds)")
