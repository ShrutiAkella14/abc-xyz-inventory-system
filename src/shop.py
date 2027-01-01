"""Phase 8: a pretend shop that runs week by week."""
import numpy as np

AVERAGE_WEEKS = 13
WEEKS_PER_YEAR = 52


def run_shop(past, wanted, usual_miss, dial, unit_cost, settings, diary=None):
    """Run many products at once. Rows are products, columns are weeks.

    past:   weekly sales before the test (nan before a product's first sale)
    wanted: what customers want in each test week
    """
    products, weeks = wanted.shape
    wait = settings["lead_time_weeks"]
    weeks_to_last = wait + settings["review_weeks"]
    keep_one_a_year = unit_cost * settings["holding_rate_per_year"]

    known = np.hstack([past[:, -AVERAGE_WEEKS:], wanted]).astype(float)
    coming = np.zeros((products, weeks + wait + 1))  # trucks, by arrival week
    sold = np.zeros((products, weeks))
    holding_cost = np.zeros(products)
    orders = np.zeros(products)
    shelf = None

    for week in range(weeks):
        # Guess from the last 13 weeks that have already passed. No peeking!
        guess = np.nanmean(known[:, week:week + AVERAGE_WEEKS], axis=1)
        active = guess > 0
        reorder = np.where(active, np.ceil(np.round(guess * weeks_to_last + usual_miss * dial, 6)), 0)
        cheapest = np.sqrt(2 * guess * WEEKS_PER_YEAR * settings["order_cost_gbp"] / keep_one_a_year)
        quantity = np.minimum(cheapest, guess * settings["max_order_weeks"])
        quantity = np.where(active, np.maximum(1, np.ceil(np.round(quantity, 6))), 0)

        if shelf is None:
            shelf = reorder + quantity  # every plan starts with a full shelf

        # Monday: the truck arrives, then we check and maybe order.
        shelf = shelf + coming[:, week]
        on_the_way = coming[:, week + 1:].sum(axis=1)
        have = shelf + on_the_way
        order = np.where(active & (have <= reorder), reorder + quantity - have, 0)
        coming[:, week + wait] += order
        orders += order > 0

        # During the week: customers buy what is on the shelf.
        start = shelf
        sold[:, week] = np.minimum(shelf, wanted[:, week])
        shelf = start - sold[:, week]
        holding_cost += (start + shelf) / 2 * keep_one_a_year / WEEKS_PER_YEAR

        if diary is not None:
            diary.append((week + 1, start[0], reorder[0], order[0], wanted[0, week], sold[0, week], shelf[0]))

    return {
        "wanted": wanted.sum(axis=1),
        "sold": sold.sum(axis=1),
        "holding_cost": holding_cost,
        "order_cost": orders * settings["order_cost_gbp"],
    }