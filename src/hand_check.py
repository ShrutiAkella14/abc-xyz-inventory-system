"""Phase 7, step 4: check one product by hand (REQ-06)."""
import duckdb
import yaml

from features import DATABASE
from policy import order_quantity, reorder_point

PRODUCT = "22423"  # REGENCY CAKESTAND 3 TIER
DIAL = 2

a = yaml.safe_load((DATABASE.parents[2] / "config" / "assumptions.yaml").read_text(encoding="utf-8"))
weeks = a["lead_time_weeks"] + a["review_weeks"]

with duckdb.connect(str(DATABASE), read_only=True) as db:
    name, guess, miss, price = db.execute(
        """SELECT n.name, m.guess_per_week, m.usual_miss, n.year_value / s.items
           FROM product_misses m
           JOIN product_numbers n ON n.stock_code = m.stock_code
           JOIN (SELECT stock_code, SUM(items) AS items FROM weekly_sales GROUP BY stock_code) s
             ON s.stock_code = m.stock_code
           WHERE m.stock_code = ?""", [PRODUCT]
    ).fetchone()

cost = price * a["unit_cost_share"]
print(f"Product: {name}\n")
print(f"Guess per week:  {guess:.3f}")
print(f"Weeks to last:   {weeks}")
print(f"Usual miss:      {miss:.3f}")
print(f"Dial:            {DIAL}")
print("\nReorder point = (guess per week x weeks to last) + (usual miss x dial), rounded up")

input("\nWork it out on a calculator, then press Enter to see the computer's answer...")

print(f"\nReorder point:   {reorder_point(guess, weeks, miss, DIAL):,}")
print(f"Average price £{price:.2f}, so we assume the shop pays £{cost:.2f}")
quantity = order_quantity(
    guess, cost, a["order_cost_gbp"], a["holding_rate_per_year"], a["max_order_weeks"])
print(f"Order quantity:  {quantity:,} (about {quantity / guess:.1f} weeks of sales)")