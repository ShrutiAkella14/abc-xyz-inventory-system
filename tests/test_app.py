"""REQ-10: the screen must give a manager what they need for every product."""
from pathlib import Path

import pandas as pd
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]
NEEDED = ["name", "price", "when_to_order", "how_much"]  # the manager types the stock


def open_app():
    return AppTest.from_file(str(ROOT / "app" / "app.py"), default_timeout=60).run()


def test_nothing_is_missing_for_any_product():
    advice = pd.read_csv(ROOT / "results" / "order_advice.csv", dtype={"code": str})
    assert advice[NEEDED].notna().all().all()
    assert (advice["price"] > 0).all() and advice["code"].is_unique


def test_low_stock_says_order():
    app = open_app()
    assert not app.exception
    app.selectbox[0].select_index(0)
    app.number_input[0].set_value(500).run()
    # Cake stand: 1,963 + 361 - 500
    assert "Order 1,824 today" in app.success[0].value


def test_enough_stock_says_wait():
    app = open_app()
    app.number_input[0].set_value(3000).run()
    assert "Wait" in app.info[0].value