"""The pretend shop must behave like the shop we worked out by hand."""
import numpy as np

from policy import order_now, order_quantity, reorder_point
from shop import run_shop

SETTINGS = {"lead_time_weeks": 2, "review_weeks": 1, "order_cost_gbp": 5.0,
            "holding_rate_per_year": 0.25, "max_order_weeks": 26}


def candles(wanted, diary=None):
    return run_shop(np.full((1, 13), 20.0), np.array([wanted]), np.array([15.0]),
                    np.array([1.0]), np.array([16.64]), SETTINGS, diary)


def test_first_five_weeks_by_hand():
    diary = []
    candles([20, 20, 20, 20, 60], diary)
    assert [row[1] for row in diary] == [125, 105, 85, 65, 45]  # on the shelf
    assert [row[3] for row in diary] == [0, 0, 0, 60, 0]        # ordered
    assert diary[4][5] == 45                                    # only 45 to sell


def test_changing_the_future_does_not_change_the_past():
    a, b = [], []
    candles([20, 20, 20, 20, 60, 20], a)
    candles([20, 20, 20, 20, 60, 999], b)
    assert [row[1:4] for row in a] == [row[1:4] for row in b]


def test_shop_uses_the_same_rules_as_policy():
    rng = np.random.default_rng(1)
    past = rng.poisson(3, (30, 13)).astype(float)
    wanted = rng.poisson(3, (30, 20))
    miss, dial, cost = rng.uniform(1, 9, 30), rng.uniform(0, 3, 30), rng.uniform(0.2, 9, 30)
    fast = run_shop(past, wanted, miss, dial, cost, SETTINGS)
    for p in range(30):
        known, trucks, shelf, sold = list(past[p]), {}, None, 0
        for week in range(20):
            guess = float(np.mean(known[-13:]))
            alarm = reorder_point(guess, 3, miss[p], dial[p])
            size = order_quantity(guess, cost[p], 5.0, 0.25, 26)
            shelf = alarm + size if shelf is None else shelf
            shelf += trucks.pop(week, 0)
            order = order_now(shelf + sum(trucks.values()), alarm, size)
            trucks[week + 2] = order
            bought = min(shelf, wanted[p, week])
            sold, shelf = sold + bought, shelf - bought
            known.append(wanted[p, week])
        assert sold == fast["sold"][p]