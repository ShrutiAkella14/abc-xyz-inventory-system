"""Phase 10: the order advice for every product. Used by the Excel file and the app."""
import json

import duckdb
import pandas as pd

from features import DATABASE
from plans import CONFIG, settings
from policy import order_quantity, reorder_point

ADVICE_DATE = "1 December 2010"  # planned with year 1 sales only
WEEKS_TO_LAST = settings["lead_time_weeks"] + settings["review_weeks"]
ONE_DIAL = json.loads((CONFIG / "learned_dials.json").read_text(encoding="utf-8"))["One dial"]["all"]


def order_advice(dial=ONE_DIAL):
    """Name, letters, price, when to order and how much, for every product."""
    with duckdb.connect(str(DATABASE), read_only=True) as db:
        table = db.execute(
            """SELECT l.stock_code AS code, l.name, l.abc, l.xyz,
                      l.year_value / s.items AS price, m.guess_per_week, m.usual_miss
               FROM product_letters l
               JOIN product_misses m ON m.stock_code = l.stock_code
               JOIN (SELECT stock_code, SUM(items) AS items FROM weekly_sales GROUP BY stock_code) s
                 ON s.stock_code = l.stock_code
               ORDER BY l.year_value DESC, l.stock_code"""
        ).df()
    table["price"] = table["price"].round(4)
    table["when_to_order"] = [reorder_point(g, WEEKS_TO_LAST, m, dial)
                              for g, m in zip(table["guess_per_week"], table["usual_miss"])]
    table["how_much"] = [
        order_quantity(g, p * settings["unit_cost_share"], settings["order_cost_gbp"],
                       settings["holding_rate_per_year"], settings["max_order_weeks"])
        for g, p in zip(table["guess_per_week"], table["price"])]
    return table


if __name__ == "__main__":
    advice = order_advice()
    print(f"Products: {len(advice):,}   Dial: {ONE_DIAL}   Missing values: {advice.isna().sum().sum()}")
    print(advice.head(5).to_string(index=False))
    advice.to_csv(DATABASE.parents[2] / "results" / "order_advice.csv", index=False)