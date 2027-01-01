# Review of the old notebook

This project started as a two-person course project in 2025. Before rebuilding it, I reviewed the old notebook. I later ran the old method again on the old data with `src/review_old_notebook.py`. It gave the same counts as the notebook, so the numbers below describe the real old method.

## What was wrong, and what I do now

| # | Problem in the old project | Why it matters | In the rebuild |
| --- | --- | --- | --- |
| 1 | It never tested whether the groups help. There was no cost, no fill rate and no simulation. | It sorted products but could not say if sorting was worth it. | Five plans race on a year of sales they have not seen |
| 2 | The data was made up: 1,000 products and 12 monthly totals. Any two months had a correlation of at least 0.989. | Real sales are much less regular, so the problem looked easier than it is. | 1,067,371 rows from a real shop, by week |
| 3 | A was the top 5% of products by count, but the slides said 80% of the money. Those A products held 67.4% of the money. | The rule and its description did not match. With the 80/95 money rule, 96 of 1,000 letters change. | A is the products that make up 80% of the money |
| 4 | The XYZ lines in the code (0.5 and 1.0) were not the lines on the slides (0.20 and 0.50). | The code gave 939 X, 59 Y and 2 Z. The slide lines give 812, 127 and 61. | One settings file, `config/segments.yaml`, used by all code |
| 5 | No product landed in AY, AZ or BZ, but the slides gave advice for AY and AZ. | That advice applied to nobody. | All nine boxes hold products |
| 6 | Three groups were chosen from "a very clear elbow". Four groups had a better silhouette (0.588 against 0.528) and were more stable (0.989 against 0.708). | The chart did not support the choice. | The rule for choosing was set before running, and uses silhouette and stability |
| 7 | The slides gave a silhouette of 0.55 to 0.65, but the notebook never calculated one. | It was a number without evidence. | Every number is printed by a script |
| 8 | Hierarchical clustering and DBSCAN were compared in words only. | The choice of K-Means was an opinion. | All three are run and scored |
| 9 | No tests, and nothing checked that a second run gives the same answer. | Mistakes could stay hidden. | Automated tests on GitHub and a repeat-run check |

## Elbow check

| Groups | Inertia | Silhouette | Agreement over 20 starts |
| --- | --- | --- | --- |
| 2 | 2,172 | 0.484 | 0.390 |
| 3 (old choice) | 1,425 | 0.528 | 0.708 |
| 4 | 687 | 0.588 | 0.989 |
| 5 | 550 | 0.554 | 0.741 |

## What was good

- The steps were in a sensible order: value, jumpiness, scaling, grouping.
- The facts were put on the same scale before K-Means.
- The old report named its own limits, such as made-up data and no cost model. This rebuild starts from those limits.

The old data and slides are not in this repository.
