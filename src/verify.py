"""Phase 9, step 3: check every requirement again and write the proof table."""
import subprocess
import sys
from hashlib import sha256
from itertools import combinations

import duckdb
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score

from features import DATABASE, load_features
from forecasts import WARM_UP, average, lazy
from policy import reorder_point

ROOT = DATABASE.parents[2]
proof = []


def record(req, what, passed, evidence, where):
    result = "Not yet" if passed is None else "Passed" if passed else "FAILED"
    proof.append((req, what, result, evidence, where))
    print(f"{req}  {result:<8} {evidence}", flush=True)


def ask(query):
    with duckdb.connect(str(DATABASE), read_only=True) as db:
        return db.execute(query).fetchone()


def fingerprints():
    """One short code per table or file. Any change gives a different code."""
    codes = {}
    with duckdb.connect(str(DATABASE), read_only=True) as db:
        for table in ("clean_sales", "rejected_sales", "weekly_sales", "product_numbers",
                      "product_letters", "product_groups", "product_misses"):
            data = db.execute(f"SELECT * FROM {table}").df()
            numbers = data.select_dtypes("number").columns
            data[numbers] = data[numbers].astype(float).round(6)
            lines = sorted(pd.util.hash_pandas_object(data, index=False))
            codes[table] = sha256(str(lines).encode()).hexdigest()[:10]
    codes["learned_dials.json"] = sha256((ROOT / "config" / "learned_dials.json").read_bytes()).hexdigest()[:10]
    race = pd.read_csv(ROOT / "results" / "race.csv").round(6)
    codes["race.csv"] = sha256(race.to_csv().encode()).hexdigest()[:10]
    return codes


raw, kept, rejected, no_reason = ask(
    """SELECT (SELECT COUNT(*) FROM raw_sales), (SELECT COUNT(*) FROM clean_sales),
              (SELECT COUNT(*) FROM rejected_sales),
              (SELECT COUNT(*) FROM rejected_sales WHERE reject_reason IS NULL)""")
record("REQ-01", "No row lost secretly", kept + rejected == raw and no_reason == 0,
       f"{kept:,} kept + {rejected:,} rejected = {raw:,} rows", "`clean_data.py`")

tests = subprocess.run([sys.executable, "-m", "pytest", "-q"], cwd=ROOT, capture_output=True, text=True)
planned, year_1 = ask(
    """SELECT (SELECT SUM(items) FROM weekly_sales),
              (SELECT SUM(quantity) FROM clean_sales
               WHERE invoice_date >= '2009-12-02' AND invoice_date < '2010-12-01')""")
record("REQ-02", "No peeking at year 2", tests.returncode == 0 and planned == year_1,
       f"All {planned:,} items used for planning are from year 1; no-peeking test passes",
       "`tests/test_shop.py`")

products, missing = ask(
    "SELECT COUNT(*), COUNT(*) FILTER (WHERE abc IS NULL OR xyz IS NULL) FROM product_letters")
record("REQ-03", "Two letters for every product", missing == 0,
       f"{products:,} products, {missing} without letters", "`make_letters.py`")

_, facts = load_features()
friends = [KMeans(n_clusters=3, n_init=1, random_state=s).fit_predict(facts) for s in range(20)]
agreement = np.mean([adjusted_rand_score(a, b) for a, b in combinations(friends, 2)])
record("REQ-04", "Stable groups", agreement >= 0.80, f"Agreement {agreement:.3f}, target 0.80", "`choose_k.py`")

with duckdb.connect(str(DATABASE), read_only=True) as db:
    weekly = db.execute("SELECT stock_code, week, items FROM weekly_sales").df()
items = weekly.pivot(index="stock_code", columns="week", values="items").sort_index().to_numpy(dtype=float)
first = (items > 0).argmax(axis=1)
week = np.arange(items.shape[1])
test = (week >= 26) & (week >= first[:, None] + WARM_UP)
ours, simple = (np.abs((m(items, first) - items)[test]).sum() / items[test].sum() for m in (average(13), lazy))
record("REQ-05", "Forecast beats the lazy guess", ours < simple,
       f"WAPE {ours:.1%} against {simple:.1%}", "`backtest.py`")

by_hand, computer = 2105, reorder_point(464.692, 3, usual_miss=354.988, dial=2)
record("REQ-06", "Correct reorder point", by_hand == computer and tests.returncode == 0,
       f"By hand {by_hand:,}, computer {computer:,}; {tests.stdout.strip().splitlines()[-1].split(' in ')[0]}",
       "`tests/test_policy.py`")

race = pd.read_csv(ROOT / "results" / "race.csv")
gap = (race["fill_rate"].max() - race["fill_rate"].min()) * 100
record("REQ-07", "Same fill rate before comparing", gap <= 0.5, f"Largest gap {gap:.2f} points, limit 0.50", "`race.py`")

runs = set(pd.read_csv(ROOT / "results" / "sensitivity.csv")["scenario"])
wanted = {f"{name} x {size}" for name in ("Delivery time", "Unit cost", "Order cost", "Holding rate")
          for size in (0.5, 1.5)}
record("REQ-08", "Assumptions tested", wanted <= runs,
       f"{len(wanted & runs)} of {len(wanted)} changed assumptions tested", "`sensitivity.py`")

print("\nREQ-09: running everything again, please wait...", flush=True)
before = fingerprints()
for script in ("clean_data", "make_weekly", "make_numbers", "make_letters", "make_groups",
               "usual_miss", "practice", "race"):
    subprocess.run([sys.executable, str(ROOT / "src" / f"{script}.py")], cwd=ROOT, check=True, capture_output=True)
after = fingerprints()
changed = [name for name in before if before[name] != after[name]]
record("REQ-09", "Same result every run", not changed,
       f"{len(before)} tables and files compared, {len(changed)} different"
       + (f": {', '.join(changed)}" if changed else ""), "`verify.py`")

record("REQ-10", "Clear screen for a manager", None, "The app is built in Phase 10", "Phase 10")

lines = ["# Proof table", "",
         "Every requirement, linked to its check and its result. Written by `src/verify.py`, not by hand.", "",
         "| ID | Requirement | Result | Evidence | Where it is checked |", "| --- | --- | --- | --- | --- |"]
lines += [f"| {a} | {b} | {c} | {d} | {e} |" for a, b, c, d, e in proof]
(ROOT / "docs" / "4_proof.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

results = [row[2] for row in proof]
print(f"\nPassed: {results.count('Passed')}   Not yet: {results.count('Not yet')}   Failed: {results.count('FAILED')}")
print("Saved docs/4_proof.md")
sys.exit(1 if "FAILED" in results else 0)