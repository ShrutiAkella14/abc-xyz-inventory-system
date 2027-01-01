"""REQ-06: the ordering rules must match answers worked out by hand."""
from policy import order_now, order_quantity, reorder_point


def test_candies():
    # 5 a day x 4 days + 6 extra
    assert reorder_point(5, 4, usual_miss=6, dial=1) == 26


def test_candles():
    # 20 a week x 3 weeks + 15 extra
    assert reorder_point(20, 3, usual_miss=15, dial=1) == 75


def test_cake_stand():
    # 464.692 x 3 + 354.988 x 2 = 2,104.052, rounded up
    assert reorder_point(464.692, 3, usual_miss=354.988, dial=2) == 2105


def test_nothing_sold_lately_means_no_order():
    assert reorder_point(0, 3, usual_miss=9, dial=2) == 0
    assert order_quantity(0, 1, 5, 0.25, 26) == 0


def test_above_the_alarm_we_wait():
    assert order_now(76, reorder=75, quantity=50) == 0


def test_at_the_alarm_we_fill_back_up():
    assert order_now(75, reorder=75, quantity=50) == 50
    assert order_now(60, reorder=75, quantity=50) == 65