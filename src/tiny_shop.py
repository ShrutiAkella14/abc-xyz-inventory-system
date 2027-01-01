"""Phase 8, step 1: watch the pretend shop sell candles for 8 weeks."""
import numpy as np

from shop import run_shop

settings = {"lead_time_weeks": 2, "review_weeks": 1, "order_cost_gbp": 5.0,
            "holding_rate_per_year": 0.25, "max_order_weeks": 26}

past = np.full((1, 13), 20.0)                                # 20 candles every week
wanted = np.array([[20, 20, 20, 20, 60, 20, 20, 20]])        # week 5 is very busy
diary = []
result = run_shop(past, wanted, usual_miss=np.array([15.0]), dial=np.array([1.0]),
                  unit_cost=np.array([16.64]), settings=settings, diary=diary)

print("Week   On shelf   Alarm   Order   Wanted   Sold   Left")
for week, shelf, alarm, order, want, sold, left in diary:
    print(f"{week:>4}{shelf:>11.0f}{alarm:>8.0f}{order:>8.0f}{want:>9.0f}{sold:>7.0f}{left:>7.0f}")

print(f"\nWanted {result['wanted'][0]:.0f}, sold {result['sold'][0]:.0f}")
print(f"Cost of keeping stock: £{result['holding_cost'][0]:.2f}")
print(f"Cost of ordering:      £{result['order_cost'][0]:.2f}")