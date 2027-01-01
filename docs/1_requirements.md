\# Requirements



\*\*Question:\*\* does ABC-XYZ segmentation lead to lower inventory cost than simpler policies at the same fill rate?



These requirements and targets were written before any code was built. They were added to GitHub later, with the results.



\## Objective tree



Read down to ask "how?" and up to ask "why?"



```mermaid

flowchart TD

&#x20;   G\["Find out if ABC-XYZ lowers inventory cost at the same fill rate"]

&#x20;   G --> T\["1. Trust the data"]

&#x20;   G --> P\["2. Make good order plans"]

&#x20;   G --> C\["3. Compare the plans fairly"]

&#x20;   G --> U\["4. Make the answer usable"]

&#x20;   T --> R1\["REQ-01 Clean, lose nothing secretly"]

&#x20;   T --> R2\["REQ-02 No peeking at year 2"]

&#x20;   T --> R9\["REQ-09 Same result every run"]

&#x20;   P --> R3\["REQ-03 Letters for every product"]

&#x20;   P --> R4\["REQ-04 Stable groups"]

&#x20;   P --> R5\["REQ-05 Forecast beats the lazy guess"]

&#x20;   P --> R6\["REQ-06 Correct reorder point"]

&#x20;   C --> R7\["REQ-07 Same fill rate first"]

&#x20;   C --> R8\["REQ-08 Test the assumptions"]

&#x20;   U --> R10\["REQ-10 Clear screen for a shop manager"]

```



\## The 10 requirements



| ID | What the system must do | Target | How we check |

| --- | --- | --- | --- |

| REQ-01 | Save every rejected data row with a reason | Kept + rejected = 100% of rows | Count the rows |

| REQ-02 | Make plans using only the past | 0 rows from year 2 used in planning | Automated tests |

| REQ-03 | Give every kept product one ABC and one XYZ letter | 100% of products | Count missing letters |

| REQ-04 | Form groups that stay nearly the same from different random starts | Average agreement (adjusted Rand index) of at least 0.80 over 20 starts | Compare the groups |

| REQ-05 | Choose a forecast that beats the lazy guess (next week = this week) | Lower WAPE than the lazy guess | Rolling backtest in year 1 |

| REQ-06 | Calculate the reorder point correctly | Equals the hand calculation, rounded up | One product by hand, automated tests |

| REQ-07 | Bring all policies to the same fill rate before comparing cost | At most 0.5 percentage points apart | Compare fill rates |

| REQ-08 | Test the result with different assumptions | 4 assumptions, each at 0.5x and 1.5x | Re-run the comparison |

| REQ-09 | Give the same result for the same data and settings | 0 differences between two runs | Run twice and compare |

| REQ-10 | Show name, price, stock on hand, when to order and how much | All 5 for 100% of products; 3 first-time users find when and how much within 1 minute | Automated check and a timed try-out |



If a target is missed, we report it. Targets are not changed afterwards to make them pass.

