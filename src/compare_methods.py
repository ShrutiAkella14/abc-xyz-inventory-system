"""Phase 5, step 2: score three ways of making piles."""
import time

import numpy as np
from sklearn.cluster import DBSCAN, AgglomerativeClustering, KMeans
from sklearn.metrics import adjusted_rand_score, silhouette_score

from features import load_features

PILES = 3
WEIGHTS = {"stable": 0.40, "clear": 0.30, "balanced": 0.20, "fast": 0.10}

products, facts = load_features()


def kmeans(x):
    return KMeans(n_clusters=PILES, n_init=20, random_state=0).fit_predict(x)


def hierarchical(x):
    return AgglomerativeClustering(n_clusters=PILES, linkage="ward").fit_predict(x)


def dbscan_with(closeness):
    return lambda x: DBSCAN(eps=closeness, min_samples=10).fit_predict(x)


def clearness(labels):
    return silhouette_score(facts, labels) if len(set(labels)) > 1 else 0.0


def stability(method):
    """Hide 20% of the products, sort again, and compare. Do it 10 times."""
    rng = np.random.default_rng(0)
    everyone = method(facts)
    scores = []
    for _ in range(10):
        chosen = rng.choice(len(facts), size=int(len(facts) * 0.8), replace=False)
        scores.append(adjusted_rand_score(everyone[chosen], method(facts[chosen])))
    return float(np.mean(scores))


# DBSCAN finds its own number of piles, but we must tell it what "close" means.
print("DBSCAN settings tried:")
options = []
for closeness in (0.2, 0.3, 0.4, 0.5, 0.6):
    labels = dbscan_with(closeness)(facts)
    piles, alone = len(set(labels) - {-1}), float(np.mean(labels == -1))
    print(f"    closeness {closeness}: {piles} piles, {alone:.1%} left alone")
    options.append((piles >= 2, clearness(labels), closeness))
best_closeness = max(options)[2]
print(f"    chosen: {best_closeness}\n")

methods = {
    "K-Means": kmeans,
    "Hierarchical": hierarchical,
    "DBSCAN": dbscan_with(best_closeness),
}

print("Method          Stable   Clear   Biggest pile   Seconds   SCORE")
for name, method in methods.items():
    start = time.perf_counter()
    labels = method(facts)
    seconds = time.perf_counter() - start
    biggest = np.unique(labels, return_counts=True)[1].max() / len(labels)

    marks = {
        "stable": max(0.0, stability(method)),
        "clear": max(0.0, clearness(labels)),
        "balanced": 1 - biggest,
        "fast": 1.0 if seconds < 2 else 0.0,
    }
    score = sum(WEIGHTS[part] * mark for part, mark in marks.items())
    print(f"{name:<14}{marks['stable']:>8.3f}{marks['clear']:>8.3f}"
          f"{biggest:>14.1%}{seconds:>11.2f}{score:>8.3f}")