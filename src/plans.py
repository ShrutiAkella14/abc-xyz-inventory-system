"""Phase 8: the five plans. They differ only in how they set the safety dial."""
from statistics import NormalDist

import duckdb
import numpy as np
import yaml

from features import DATABASE
from shop import WEEKS_PER_YEAR, run_shop

CONFIG = DATABASE.parents[2] / "config"
settings = yaml.safe_load((CONFIG / "assumptions.yaml").read_text(encoding="utf-8"))
rules = yaml.safe_load((CONFIG / "race.yaml").read_text(encoding="utf-8"))
DIALS = np.round(np.arange(0, 10.01, 0.1), 1)  # every dial setting we try


def load_products():
    """Everything the plans may know. Year 1 only."""
    with duckdb.connect(str(DATABASE), read_only=True) as db:
        products = db.execute(
            """SELECT l.stock_code, l.abc, l.abc || l.xyz AS box, g.pile, m.usual_miss,
                      w.price, w.average_week
               FROM product_letters l
               JOIN product_groups g ON g.stock_code = l.stock_code
               JOIN product_misses m ON m.stock_code = l.stock_code
               JOIN (SELECT n.stock_code, n.year_value / SUM(s.items) AS price, n.average_week
                     FROM product_numbers n JOIN weekly_sales s ON s.stock_code = n.stock_code
                     GROUP BY n.stock_code, n.year_value, n.average_week) w ON w.stock_code = l.stock_code
               ORDER BY l.stock_code"""
        ).df()
        weekly = db.execute(
            """SELECT stock_code, week, CASE WHEN after_first_sale THEN items END AS items
               FROM weekly_sales"""
        ).df()
    past = weekly.pivot(index="stock_code", columns="week", values="items").sort_index()
    return products, past.to_numpy(dtype=float)


def groups_for(products):
    """Which products share a dial in each plan?"""
    return {
        "One dial": np.array(["all"] * len(products)),
        "ABC": products["abc"].to_numpy(),
        "ABC-XYZ": products["box"].to_numpy(),
        "K-Means": products["pile"].astype(str).to_numpy(),
    }


def learn_dials(groups, sold, cost, wanted, target):
    """Find the cheapest dial for each group that reaches the target together.

    sold and cost hold the practice results: one row per dial, one column per product.
    """
    names = np.unique(groups)
    sold_g = np.array([sold[:, groups == n].sum(axis=1) for n in names])
    cost_g = np.array([cost[:, groups == n].sum(axis=1) for n in names])

    def choose(worth):  # worth = how many pounds one more item sold is worth
        return np.argmax(worth * sold_g - cost_g, axis=1)

    low, high = 0.0, 1e6
    for _ in range(200):
        middle = (low + high) / 2
        reached = sold_g[np.arange(len(names)), choose(middle)].sum() >= target * wanted
        low, high = (low, middle) if reached else (middle, high)
    return {str(n): float(DIALS[i]) for n, i in zip(names, choose(high))}


def cost_based_dial(products, worth):
    """A dial for every product: cheap to keep means a higher dial."""
    keep = products["price"].to_numpy() * settings["unit_cost_share"] * settings["holding_rate_per_year"]
    per_year = products["average_week"].to_numpy() * WEEKS_PER_YEAR
    order = np.minimum(np.sqrt(2 * per_year * settings["order_cost_gbp"] / keep),
                       per_year / WEEKS_PER_YEAR * settings["max_order_weeks"])
    risk = np.clip(keep * order / (worth * per_year), 1e-9, 0.5)  # chance of an empty shelf we accept
    return np.array([NormalDist().inv_cdf(1 - r) for r in risk])


def play(products, past, wanted, dial):
    """Run the pretend shop for all products with the given dials."""
    unit_cost = products["price"].to_numpy() * settings["unit_cost_share"]
    return run_shop(past, wanted, products["usual_miss"].to_numpy(), dial, unit_cost, settings)