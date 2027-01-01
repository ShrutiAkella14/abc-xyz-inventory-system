"""Six ways to guess next week's sales. Each guess uses only earlier weeks."""
import numpy as np

WARM_UP = 13  # weeks we watch a product before we start guessing


def lazy(items, first):
    """Next week will be the same as this week."""
    guess = np.full(items.shape, np.nan)
    guess[:, 1:] = items[:, :-1]
    return guess


def average(weeks):
    """Next week will be the average of the last few weeks."""
    def method(items, first):
        guess = np.full(items.shape, np.nan)
        for t in range(weeks, items.shape[1]):
            guess[:, t] = items[:, t - weeks:t].mean(axis=1)
        return guess
    return method


def smoothing(speed):
    """Keep a running guess, and move it a little toward each new week."""
    def method(items, first):
        guess = np.full(items.shape, np.nan)
        for p, start in enumerate(first):
            ready = start + WARM_UP
            if ready >= items.shape[1]:
                continue
            level = items[p, start:ready].mean()
            guess[p, ready] = level
            for t in range(ready, items.shape[1] - 1):
                level += speed * (items[p, t] - level)
                guess[p, t + 1] = level
        return guess
    return method


def croston(speed, corrected=False):
    """For products that often sell 0: guess the sale size and the gap between sales."""
    shrink = 1 - speed / 2 if corrected else 1.0  # SBA correction

    def method(items, first):
        guess = np.full(items.shape, np.nan)
        for p, start in enumerate(first):
            ready = start + WARM_UP
            if ready >= items.shape[1]:
                continue
            sold = np.flatnonzero(items[p, start:ready])
            size = items[p, start:ready][sold].mean()
            gap = WARM_UP / len(sold)
            waited = WARM_UP - sold[-1]
            guess[p, ready] = shrink * size / gap
            for t in range(ready, items.shape[1] - 1):
                if items[p, t] > 0:
                    size += speed * (items[p, t] - size)
                    gap += speed * (waited - gap)
                    waited = 1
                else:
                    waited += 1
                guess[p, t + 1] = shrink * size / gap
        return guess
    return method


METHODS = {
    "Lazy guess": lazy,
    "Average of 4 weeks": average(4),
    "Average of 13 weeks": average(13),
    "Smoothing": smoothing(0.1),
    "Croston": croston(0.1),
    "SBA": croston(0.1, corrected=True),
}