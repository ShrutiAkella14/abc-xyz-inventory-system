"""Phase 5, step 1: how many piles should K-Means make?"""
from itertools import combinations

from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score, silhouette_score

from features import load_features

STARTS = 20

products, facts = load_features()
print(f"Products to sort: {len(products):,}\n")
print("Piles   Looseness   Clearness   Agreement")

for k in range(3, 10):
    # Best result out of 20 tries.
    best = KMeans(n_clusters=k, n_init=STARTS, random_state=0).fit(facts)
    clearness = silhouette_score(facts, best.labels_)

    # Ask 20 different "friends", then compare every pair of answers.
    friends = [
        KMeans(n_clusters=k, n_init=1, random_state=seed).fit_predict(facts)
        for seed in range(STARTS)
    ]
    scores = [adjusted_rand_score(a, b) for a, b in combinations(friends, 2)]
    agreement = sum(scores) / len(scores)

    print(f"{k:>5}{best.inertia_:>12,.0f}{clearness:>12.3f}{agreement:>12.3f}")