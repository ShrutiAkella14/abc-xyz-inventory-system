"""Phase 5, step 3: save the K-Means piles and compare them with our letters."""
import duckdb
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score

from features import DATABASE, load_features

products, facts = load_features()
products["pile"] = KMeans(n_clusters=3, n_init=20, random_state=0).fit_predict(facts)

# K-Means numbers its piles at random, so rename them: 1 earns the most.
order = products.groupby("pile")["year_value"].median().sort_values(ascending=False).index
products["pile"] = products["pile"].map({old: new for new, old in enumerate(order, start=1)})

print("A typical product in each pile (the middle one)\n")
print("Pile  Products   Money a year   Items a week      CV   Share of money")
total = products["year_value"].sum()
for pile, group in products.groupby("pile"):
    print(f"{pile:>4}{len(group):>10,}{'£' + format(group['year_value'].median(), ',.0f'):>15}"
          f"{group['average_week'].median():>15,.1f}{group['cv'].median():>8.2f}"
          f"{group['year_value'].sum() / total:>17.1%}")

print("\nWhere did our boxes go?\n")
boxes = products["abc"] + products["xyz"]
table = products.groupby([boxes, "pile"]).size().unstack(fill_value=0)
print("Box " + "".join(f"{'Pile ' + str(p):>9}" for p in table.columns))
for box, row in table.iterrows():
    print(f"{box:<4}" + "".join(f"{n:>9,}" for n in row))

print(f"\nAgreement with ABC letters: {adjusted_rand_score(products['abc'], products['pile']):.3f}")
print(f"Agreement with XYZ letters: {adjusted_rand_score(products['xyz'], products['pile']):.3f}")

with duckdb.connect(str(DATABASE)) as db:
    db.register("sorted_products", products[["stock_code", "pile"]])
    # Pile 0 is for products that are too new to sort.
    db.execute(
        """CREATE OR REPLACE TABLE product_groups AS
           SELECT l.stock_code, CAST(COALESCE(s.pile, 0) AS INTEGER) AS pile
           FROM product_letters l
           LEFT JOIN sorted_products s ON s.stock_code = l.stock_code
           ORDER BY l.stock_code"""
    )
    saved, too_new, everyone = db.execute(
        """SELECT COUNT(*), COUNT(*) FILTER (WHERE pile = 0),
                  (SELECT COUNT(*) FROM product_letters) FROM product_groups"""
    ).fetchone()

assert saved == everyone, "Some products have no pile!"
print(f"\nSaved {saved:,} products, {too_new:,} of them too new to sort (pile 0).")