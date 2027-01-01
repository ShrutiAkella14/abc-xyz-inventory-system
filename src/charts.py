"""Phase 9, step 1: draw the five charts that tell the story."""
import duckdb
import matplotlib

matplotlib.use("Agg")  # draw straight to files, no window
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap

from features import DATABASE
from forecasts import METHODS, WARM_UP

ROOT = DATABASE.parents[2]
CHARTS = ROOT / "docs" / "charts"
CHARTS.mkdir(parents=True, exist_ok=True)

BLUE, GREY, INK, SOFT, LINE = "#257de0", "#c4c4c4", "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "text.color": INK,
                     "axes.labelcolor": SOFT, "xtick.color": SOFT, "ytick.color": INK})


def new_chart(title, note, size=(9, 5)):
    fig, ax = plt.subplots(figsize=size)
    fig.subplots_adjust(top=0.80, bottom=0.13, left=0.20, right=0.94)
    fig.text(0.03, 0.93, title, fontsize=15, fontweight="bold")
    fig.text(0.03, 0.87, note, fontsize=10.5, color=SOFT)
    for side in ("top", "right", "left", "bottom"):
        ax.spines[side].set_visible(False)
    ax.tick_params(length=0, pad=6)
    return fig, ax


def save(fig, name):
    fig.savefig(CHARTS / name, dpi=160, facecolor="white")
    plt.close(fig)
    print(f"    docs/charts/{name}")


def bars(names, values, label, highlight, title, note, name):
    """Sideways bars. Blue marks the one to look at."""
    fig, ax = new_chart(title, note, (9, 1.9 + 0.55 * len(names)))
    spots = np.arange(len(names))[::-1]
    ax.barh(spots, values, height=0.55, color=[BLUE if n in highlight else GREY for n in names])
    for spot, value in zip(spots, values):
        ax.text(value + max(values) * 0.01, spot, label(value), va="center", fontsize=11)
    ax.set_yticks(spots, names)
    ax.set_xticks([])
    ax.set_xlim(0, max(values) * 1.12)
    save(fig, name)


with duckdb.connect(str(DATABASE), read_only=True) as db:
    letters = db.execute("SELECT * FROM product_letters ORDER BY year_value DESC, stock_code").df()
    weekly = db.execute("SELECT stock_code, week, items FROM weekly_sales").df()

print("Saved:")

# 1. The money curve: a few products earn most of the money.
share = letters["year_value"].cumsum() / letters["year_value"].sum() * 100
part = np.arange(1, len(letters) + 1) / len(letters) * 100
a_part = (letters["abc"] == "A").mean() * 100
fig, ax = new_chart(f"{a_part:.0f}% of products bring in 80% of the money",
                    f"Year 1 sales of {len(letters):,} products, from biggest to smallest")
ax.fill_between(part, share, color=BLUE, alpha=0.10, linewidth=0)
ax.plot(part, share, color=BLUE, linewidth=2)
ax.axhline(80, color=SOFT, linewidth=1.5, dashes=(6, 4))
ax.text(100, 76, "80% line", ha="right", va="top", color=SOFT)
ax.plot([a_part], [80], "o", color=BLUE, markersize=9, markeredgecolor="white", markeredgewidth=2)
ax.text(a_part + 2, 71, f"{(letters['abc'] == 'A').sum():,} A products", va="center")
ax.set(xlim=(0, 100), ylim=(0, 102), xlabel="Share of products", ylabel="Share of money")
ax.xaxis.set_major_formatter("{x:.0f}%")
ax.yaxis.set_major_formatter("{x:.0f}%")
ax.grid(axis="y", color=LINE, linewidth=1)
ax.set_axisbelow(True)
save(fig, "1_money_curve.png")

# 2. The nine boxes.
count = letters.pivot_table(index="abc", columns="xyz", values="stock_code", aggfunc="count").fillna(0)
money = letters.pivot_table(index="abc", columns="xyz", values="year_value", aggfunc="sum").fillna(0)
money = money / letters["year_value"].sum() * 100
top_box = money.stack().idxmax()
fig, ax = new_chart(f"One box, {top_box[0]}{top_box[1]}, brings in {money.to_numpy().max():.1f}% of the money",
                    "Share of year 1 sales in each box, and number of products", (8, 5.4))
shades = LinearSegmentedColormap.from_list("blue", ["#eaf3fe", "#9dc8f7", "#338ced", "#0f4a96"])
ax.pcolormesh(money.to_numpy()[::-1], cmap=shades, vmin=0, edgecolor="white", linewidth=3)
for i, abc in enumerate(money.index[::-1]):
    for j, xyz in enumerate(money.columns):
        value = money.loc[abc, xyz]
        color = "white" if value > money.to_numpy().max() * 0.55 else INK
        ax.text(j + 0.5, i + 0.58, f"{value:.1f}%", ha="center", va="center", fontsize=15,
                fontweight="bold", color=color)
        ax.text(j + 0.5, i + 0.30, f"{count.loc[abc, xyz]:,.0f} products", ha="center",
                va="center", fontsize=10, color=color)
ax.set_xticks([0.5, 1.5, 2.5], ["X  steady", "Y  in between", "Z  jumpy"])
ax.set_yticks([0.5, 1.5, 2.5], ["C  small money", "B  medium money", "A  big money"])
save(fig, "2_nine_boxes.png")

# 3. The forecast contest, same test as backtest.py.
table = weekly.pivot(index="stock_code", columns="week", values="items").sort_index()
items = table.to_numpy(dtype=float)
first = (items > 0).argmax(axis=1)
position = np.arange(items.shape[1])
test = (position >= 26) & (position >= first[:, None] + WARM_UP)
wape = pd.Series({name: np.abs((method(items, first) - items)[test]).sum() / items[test].sum() * 100
                  for name, method in METHODS.items()}).sort_values()
bars(list(wape.index), wape.to_numpy(), lambda v: f"{v:.1f}%", [wape.index[0]],
     f"{wape.index[0]}: the smallest misses",
     "Size of the misses (WAPE), weeks 27 to 52 of year 1. Lower is better.", "3_forecast_contest.png")

# 4. The race.
race = pd.read_csv(ROOT / "results" / "race.csv").sort_values("total")
base = race.loc[race["plan"] == "One dial", "total"].iloc[0]
boxes = race.loc[race["plan"] == "ABC-XYZ", "total"].iloc[0] / base - 1
word = "more" if boxes > 0 else "less"
bars(list(race["plan"]), race["total"].to_numpy(), lambda v: f"£{v:,.0f}", ["ABC-XYZ"],
     f"ABC-XYZ cost {abs(boxes):.1%} {word} than one simple rule",
     "Simulated cost of keeping and ordering stock in year 2. Every plan served 95% of items.",
     "4_the_race.png")

# 5. Does the answer hold when our assumptions change?
runs = pd.read_csv(ROOT / "results" / "sensitivity.csv").pivot(index="scenario", columns="plan", values="total")
change = ((runs["ABC-XYZ"] / runs["One dial"] - 1) * 100).sort_values()
losses = int((change > 0).sum())
fig, ax = new_chart(f"ABC-XYZ cost more in {losses} of {len(change)} tests",
                    "Extra simulated cost compared with one dial, when our assumptions change", (9, 6.4))
spots = np.arange(len(change))
ax.barh(spots, change, height=0.55, color=[BLUE if n == "Our assumptions" else GREY for n in change.index])
for spot, value in zip(spots, change):
    ax.text(value + (0.1 if value >= 0 else -0.1), spot, f"{value:+.1f}%", va="center",
            ha="left" if value >= 0 else "right")
ax.axvline(0, color=SOFT, linewidth=1)
ax.set_yticks(spots, change.index)
ax.set_xticks([])
ax.set_xlim(min(0, change.min() * 1.25), max(0, change.max()) * 1.15 + 0.1)
save(fig, "5_changed_assumptions.png")