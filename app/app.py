"""Phase 10, step 2: a simple screen for a shop manager (REQ-10)."""
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from policy import order_now  # noqa: E402

st.set_page_config(page_title="Stock advice", page_icon="📦")


@st.cache_data
def load():
    advice = pd.read_csv(ROOT / "results" / "order_advice.csv", dtype={"code": str})
    race = pd.read_csv(ROOT / "results" / "race.csv").sort_values("total")
    return advice, race


advice, race = load()
st.title("📦 What should I order today?")
tab_order, tab_race = st.tabs(["Order advice", "Which plan is cheaper?"])

with tab_order:
    labels = (advice["name"].str.strip() + "  (" + advice["code"] + ")").tolist()
    choice = st.selectbox("1. Find a product (type part of its name)", labels)
    product = advice.iloc[labels.index(choice)]
    left, right = st.columns(2)
    stock = left.number_input("2. How many are on the shelf?", min_value=0, value=0, step=1)
    coming = right.number_input("3. How many are already on the way?", min_value=0, value=0, step=1)

    alarm, amount = int(product["when_to_order"]), int(product["how_much"])
    order = int(order_now(stock + coming, alarm, amount))
    if amount == 0:
        st.info("**Do not order.** Nobody bought this in the last 13 weeks.")
    elif order > 0:
        st.success(f"**Order {order:,} today.**")
    else:
        st.info(f"**Wait.** Order when {alarm:,} or fewer are left.")

    price, when, much = st.columns(3)
    price.metric("Average price", f"£{product['price']:,.2f}")
    when.metric("Order when this many are left", f"{alarm:,}")
    much.metric("Usual order size", f"{amount:,}")
    st.caption("Advice for 1 December 2010, from one year of sales. Delivery time and costs are assumptions. "
               "'Left' counts the shelf plus what is on the way. If you have less, the order is bigger, to fill back up.")

with tab_race:
    base = race.loc[race["plan"] == "One dial", "total"].iloc[0]
    extra = race.loc[race["plan"] == "ABC-XYZ", "total"].iloc[0] / base - 1
    st.subheader(f"In the main test, ABC-XYZ cost {abs(extra):.1%} {'more' if extra > 0 else 'less'} than one simple rule")
    st.write("The exact gap is uncertain: a stricter extra check gave anything from 0.6% less to 37.8% more.")
    st.write("Five plans ran the same pretend shop for a year. Every plan served 95% of the items customers wanted.")
    table = pd.DataFrame({
        "Plan": race["plan"],
        "Simulated cost": race["total"].map("£{:,.0f}".format),
        "Compared with One dial": (race["total"] / base - 1).map("{:+.1%}".format),
        "Missed sales": race["missed_sales"].map("£{:,.0f}".format),
    })
    st.bar_chart(race, x="plan", y="total", horizontal=True, sort=False, x_label="", y_label="Simulated cost (£)")
    st.dataframe(table, hide_index=True)
    st.caption("All costs are simulated and depend on our assumptions. They are not savings.")