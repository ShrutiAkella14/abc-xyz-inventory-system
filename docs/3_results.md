# Results

All costs are **simulated** and depend on the assumptions in `config/assumptions.yaml`. They are not savings.

## Answer

**ABC-XYZ did not lower the simulated inventory cost. At the same fill rate it cost 6.2% more than one safety setting for every product, and it cost more in the base case and all 10 changed scenarios. A stricter extra check (below) did not confirm the size of this gap: it ranged from 0.6% less to 37.8% more.**

![The race](charts/4_the_race.png)

| Plan | Fill rate | Simulated cost | Compared with one dial | Missed sales |
| --- | --- | --- | --- | --- |
| Cost-based | 95.01% | £351,006 | -5.1% | £531,477 |
| One dial | 95.01% | £369,686 | | £448,192 |
| ABC | 95.00% | £378,636 | +2.4% | £460,947 |
| K-Means | 95.00% | £381,918 | +3.3% | £451,171 |
| ABC-XYZ | 95.01% | £392,679 | +6.2% | £449,833 |

The rules of this race were committed before year 2 was opened (commit `8cba7b4`).

![Changed assumptions](charts/5_changed_assumptions.png)

## Why ABC-XYZ lost

In the main practice round on year 1, ABC-XYZ was the cheapest plan. In year 2 it was the most expensive. When it was allowed to learn from year 2 itself, it cost 10.2% less than one dial. So the nine boxes could help if the right settings were known, but the settings learned from the past did not carry over. This fits overfitting. The practice also covered only June to November, so a different season mix may be part of the reason. We did not separate the two.

## Extra check: a fair practice round

**Weakness.** The plans practise on weeks 27 to 52 of year 1, but the letters, K-Means groups and usual misses were worked out from all 52 weeks. The practice had seen part of its own answers. Year 2 was never used for planning.

**Check.** `fair_practice.py` works them out from weeks 1 to 26 only. With all 52 weeks it matches the original scripts. Many dials then stopped at 10, the top of the search, so `fair_practice_wide.py` searches up to 60 in three versions. Each script was committed before it was run on the real data, but after year 2 had been opened.

Simulated cost on year 2, compared with one dial:

| Version | ABC | ABC-XYZ | K-Means |
| --- | --- | --- | --- |
| Main result | +2.4% | +6.2% | +3.3% |
| Fair, dials up to 10 | +9.2% | +9.6% | -4.1% |
| Fair, up to 60, add | +51.9% | +37.8% | +26.0% |
| Fair, up to 60, multiply | +6.7% | -0.6% | -4.7% |
| Fair, up to 60, add, no dial for new products | +51.9% | +37.8% | +78.2% |

**Rule set before the wider run:** the ABC-XYZ answer holds only if it costs over 1% more than one dial in all three wide versions. **It did not hold.** In the multiply version the two are a draw.

**What we can say.** Unless it had already seen year 2, ABC-XYZ was never more than 1% cheaper than one dial, so we found no clear benefit. How much more it costs depends on how the dials are scaled to reach 95%. For K-Means the answer changes sign, so it is undecided.

The fair practice also needed a much higher single dial (9.9 instead of 1.6). Year 2 itself needed about 1.3 with full-year misses, so the order advice keeps 1.6.

## Steps on the way

**Data.** 1,067,371 rows loaded, 1,009,325 kept and 58,046 rejected with a reason.

| Reason | Rows |
| --- | --- |
| Repeated in both tabs | 22,523 |
| Cancellation | 19,165 |
| Price is zero or less | 5,973 |
| Sale was cancelled later | 5,763 |
| Not a product (postage, fees, vouchers) | 4,622 |

**Letters.** 917 A products (22.6%) bring in 80% of the money.

![Money curve](charts/1_money_curve.png)
![Nine boxes](charts/2_nine_boxes.png)

**Groups.** Weights were set before scoring: stable 40%, clear 30%, balanced 20%, fast 10%.

| Method | Stable | Clear (silhouette) | Biggest group | Score |
| --- | --- | --- | --- | --- |
| K-Means, 3 groups (chosen) | 0.990 | 0.365 | 45.3% | 0.715 |
| DBSCAN | 0.814 | 0.224 | 91.6% | 0.509 |
| Hierarchical | 0.364 | 0.325 | 50.1% | 0.443 |

**Forecast.** The average of the last 13 weeks had the smallest misses: WAPE 77.4% against 90.1% for the lazy guess. It guesses 9.0% too low overall.

![Forecast contest](charts/3_forecast_contest.png)

**Ordering rules.** The reorder point for one product was 2,105 by hand and by computer.

## Limitations

- Lead time (2 weeks, never late), unit cost (60% of price), order cost (£5) and holding rate (25% a year) are assumptions.
- Cost-based had the lowest stock cost but missed £83,285 more in sales than one dial. At the 40% margin we assume, the lost earnings are larger than the lower stock cost. Counting items favours cheap products.
- The cheapest plan depends on the target. At a 98% fill rate, ABC was cheapest.
- Sales are not the same as demand. If a shelf was empty, the missed sales are not in the data.
- 652 products new in year 2 were left out: 18.8% of items and 20.9% of money.
- The main practice round used full-year letters, groups and misses. See the extra check.
- One shop and one test year. Another shop could give a different answer.

## Data

Chen, D. (2012). Online Retail II [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5CG6D. License: CC BY 4.0. We removed rows as described above.
