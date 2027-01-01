"""Phase 7, step 3: when to order, and how much."""
from math import ceil, sqrt

WEEKS_PER_YEAR = 52


def round_up(number):
    """Round up to whole items. The inner round removes tiny computer errors."""
    return ceil(round(number, 6))


def reorder_point(guess_per_week, weeks_to_last, usual_miss, dial):
    """Order when this many items, or fewer, are left."""
    if guess_per_week <= 0:
        return 0  # nothing sold lately, so do not restock
    return round_up(guess_per_week * weeks_to_last + usual_miss * dial)


def order_quantity(guess_per_week, unit_cost, order_cost, holding_rate, max_weeks):
    """Balance the cost of ordering often against the cost of storing a lot."""
    if guess_per_week <= 0:
        return 0
    per_year = guess_per_week * WEEKS_PER_YEAR
    keep_one_a_year = unit_cost * holding_rate
    cheapest = sqrt(2 * per_year * order_cost / keep_one_a_year)
    return max(1, round_up(min(cheapest, guess_per_week * max_weeks)))


def order_now(left_and_coming, reorder, quantity):
    """At the weekly check: how many to order, if any."""
    if left_and_coming > reorder or quantity == 0:
        return 0
    return reorder + quantity - left_and_coming  # fill back up