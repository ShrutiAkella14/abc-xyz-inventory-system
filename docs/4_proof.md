# Proof table

Every requirement, linked to its check and its result. Written by `src/verify.py`, not by hand.

| ID | Requirement | Result | Evidence | Where it is checked |
| --- | --- | --- | --- | --- |
| REQ-01 | No row lost secretly | Passed | 1,009,325 kept + 58,046 rejected = 1,067,371 rows | `clean_data.py` |
| REQ-02 | No peeking at year 2 | Passed | All 5,456,152 items used for planning are from year 1; no-peeking test passes | `tests/test_shop.py` |
| REQ-03 | Two letters for every product | Passed | 4,060 products, 0 without letters | `make_letters.py` |
| REQ-04 | Stable groups | Passed | Agreement 0.994, target 0.80 | `choose_k.py` |
| REQ-05 | Forecast beats the lazy guess | Passed | WAPE 77.4% against 90.1% | `backtest.py` |
| REQ-06 | Correct reorder point | Passed | By hand 2,105, computer 2,105; 9 passed | `tests/test_policy.py` |
| REQ-07 | Same fill rate before comparing | Passed | Largest gap 0.01 points, limit 0.50 | `race.py` |
| REQ-08 | Assumptions tested | Passed | 8 of 8 changed assumptions tested | `sensitivity.py` |
| REQ-09 | Same result every run | Passed | 9 tables and files compared, 0 different | `verify.py` |
| REQ-10 | Clear screen for a manager | Not yet | The app is built in Phase 10 | Phase 10 |
