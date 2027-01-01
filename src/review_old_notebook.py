"""Run the old course method again and test its claims. Use: python src/review_old_notebook.py path/to/inventory_data.csv"""
import sys
from itertools import combinations

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score, silhouette_score
from sklearn.preprocessing import StandardScaler

data = pd.read_csv(sys.argv[1])
months = data.filter(like="_Demand")
average = months.mean(axis=1)
cv = months.std(axis=1) / average
value = data["Total_Annual_Units"] * data["Price_Per_Unit"]
facts = StandardScaler().fit_transform(np.column_stack([average, cv, value]))

abc = pd.qcut(value, [0, 0.80, 0.95, 1], labels=["C", "B", "A"]).astype(str)
xyz = pd.Series(np.select([cv <= 0.5, cv <= 1.0], ["X", "Y"], "Z"))
print("Old boxes:", (abc + xyz).value_counts().to_dict())
print("Share of money in A, B, C:", (value.groupby(abc).sum() / value.sum()).round(3).to_dict())

ranked = value.sort_values(ascending=False)
before = (ranked.cumsum() - ranked) / ranked.sum()
by_money = pd.Series(np.select([before < 0.80, before < 0.95], ["A", "B"], "C"), index=ranked.index).sort_index()
print("With the 80/95 money rule:", by_money.value_counts().to_dict(), "  Letters that change:", (by_money != abc).sum())

slides = np.select([cv < 0.2, cv <= 0.5], ["X", "Y"], "Z")
print("With the XYZ lines on the slides:", pd.Series(slides).value_counts().to_dict())
print("Smallest correlation between two months:", round(months.corr().to_numpy().min(), 3))

print("\nGroups  Inertia  Silhouette  Agreement over 20 starts")
for k in (2, 3, 4, 5):
    old = KMeans(k, n_init=1, random_state=42).fit(facts)  # one start, as in the notebook
    starts = [KMeans(k, n_init=1, random_state=s).fit_predict(facts) for s in range(20)]
    agree = np.mean([adjusted_rand_score(a, b) for a, b in combinations(starts, 2)])
    print(f"{k:>6}{old.inertia_:>9,.0f}{silhouette_score(facts, old.labels_):>12.3f}{agree:>12.3f}")
