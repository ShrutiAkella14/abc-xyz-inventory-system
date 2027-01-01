# Design

## How the parts fit together

```mermaid
flowchart TD
    A["1 Clean the sales data"] -->|year 1| B["2 Sort: ABC-XYZ"]
    A -->|year 1| C["3 Group: K-Means"]
    A -->|year 1| D["4 Forecast"]
    B --> E["5 Plan: when and how much to order"]
    C --> E
    D --> E
    E --> F["6 Test: simulated shop"]
    A -->|year 2 only goes here| F
    F --> G["7 Show the manager"]
    E --> G
```

## What each part hands over

| Part | Gets | Hands over | Code |
| --- | --- | --- | --- |
| 1 Clean | Raw sales rows | Clean rows; rejected rows with reasons | `load_raw.py`, `clean_data.py` |
| 2 Sort | Year 1 weekly sales | Two letters per product | `make_weekly.py`, `make_numbers.py`, `make_letters.py` |
| 3 Group | Money, items per week, CV | One group number per product | `make_groups.py` |
| 4 Forecast | Year 1 weekly sales | Guess per week and usual miss | `backtest.py`, `usual_miss.py` |
| 5 Plan | Letters, groups, forecast, assumptions | Reorder point and order quantity | `policy.py`, `plans.py` |
| 6 Test | Plans, year 2 sales, assumptions | Simulated cost and fill rate | `shop.py`, `race.py`, `sensitivity.py` |
| 7 Show | Results of parts 5 and 6 | Screen and Excel file | `advice.py`, `app/app.py`, `make_excel.py` |

## V-model

Each plan on the left has a matching check on the right.

| Plan | Matching check |
| --- | --- |
| Need: is ABC-XYZ worth using? | Validation: the year 2 race, and people trying the app |
| 10 requirements | The proof table |
| 7 parts and what they pass on | Checks inside each script, such as "no rows lost" |
| Single rules, such as the reorder point | Automated tests in `tests/` |

## FMEA: what could go wrong

Ratings are judgements. F-01 to F-10 were written before building. F-11 to F-14 were found while building or reviewing.

| ID | Part | What could go wrong | How bad | How likely | What we did |
| --- | --- | --- | --- | --- | --- |
| F-01 | Clean | A typing mistake, such as 5000 instead of 5 | High | Medium | Looked at the five biggest sales. They look like real bulk orders and were kept. |
| F-02 | Clean | Cancelled orders count as sales | High | High | Removed 19,165 cancellations and 5,763 matching sales. 0.77% of items are still overcounted. |
| F-03 | Sort | Weeks with no sales are skipped, so jumpy products look steady | High | High | Added the zeros: 54.8% of product-weeks |
| F-04 | Group | One unlucky start gives poor groups | Medium | Medium | 20 starts; agreement 0.994 |
| F-05 | Forecast | Year 2 is used while planning | High | Medium | Year 2 is loaded only by the race; automated no-peeking test |
| F-06 | Plan | Days and weeks are mixed up | High | Medium | Units in every setting name; one product checked by hand |
| F-07 | Test | Policies compared at different fill rates | High | Medium | All tuned to 95%, within 0.01 points |
| F-08 | Test | Assumed costs or lead time are wrong | High | High | 11 scenarios; ABC-XYZ cost more than one dial in all of them |
| F-09 | Test | Products new in year 2 have no history | Medium | High | 652 products left out and reported: 18.8% of items |
| F-10 | Show | Simulated cost is read as guaranteed savings | High | Medium | Results are labelled "simulated" |
| F-11 | Clean | 1 to 9 December 2010 is in both Excel tabs | High | Certain | Removed 22,523 repeated rows |
| F-12 | Plan | Order quantity is smaller than one week of sales | High | Certain | Changed the rule to fill back up to a full level |
| F-13 | Plan | Products that stopped selling keep being ordered | Medium | High | No orders after 13 weeks without a sale |
| F-14 | Test | The practice round uses facts from the weeks it practises on | High | Certain | Found after the race. Ran a fair practice and reported that the size of the gap is uncertain |
