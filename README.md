# Does ABC-XYZ lower inventory cost?

![tests](https://github.com/ShrutiAkella14/abc-xyz-inventory-system/actions/workflows/tests.yml/badge.svg)

ABC-XYZ sorts products by how much money they bring in (ABC) and how steady their sales are (XYZ). It is often used to decide how much stock to keep. I tested whether it really costs less than simpler rules.

**Answer: not in this simulation.** With the same share of items served (95%), ABC-XYZ cost **6.2% more** than one safety setting for every product. It also cost more in the base case and in all 10 changed scenarios. A stricter extra check gave a less certain gap: from 0.6% less (a draw by my 1% rule) to 37.8% more. Unless it had already seen the test year, ABC-XYZ was never more than 1% cheaper.

**[Try the app online](https://shruti-inventory.streamlit.app)**

![Result of the race](docs/charts/4_the_race.png)

All costs are simulated and depend on my assumptions. They are not savings.

## What I did

1. **Cleaned** 1,067,371 rows of real sales from a UK online shop. Every rejected row has a reason.
2. **Sorted** 4,060 products with ABC-XYZ and compared three clustering methods.
3. **Tested** six forecasting methods. A simple 13-week average had the smallest misses.
4. **Built** ordering rules: when to order, and how much.
5. **Raced** five plans in a simulated shop, using a second year of sales that the plans had never seen. The race rules were saved before that year was opened.

## Why ABC-XYZ lost

It was the cheapest plan in the main practice round and the most expensive in the test. Its nine settings fitted the past closely but did not carry over to the next year, which fits overfitting. When it was allowed to learn from the test year itself, it cost 10.2% less than one setting, so the groups could help if the right settings were known.

I later found a weakness: the practice round used product groups and forecast errors worked out from the whole year, including the weeks it practised on. Year 2 was never used for planning. I ran the practice again with the first 26 weeks only. The size of the gap then depended strongly on how the settings were scaled, so I trust the direction (no clear benefit from ABC-XYZ) more than the exact 6.2%. See [Results](docs/3_results.md).

## Proof

| Document | What it shows |
| --- | --- |
| [Old notebook review](docs/0_old_notebook_review.md) | What was wrong in the course version and what changed |
| [Requirements](docs/1_requirements.md) | Objective tree and 10 requirements with targets |
| [Design](docs/2_design.md) | System diagram, V-model and FMEA |
| [Results](docs/3_results.md) | All results, charts and limitations |
| [Proof table](docs/4_proof.md) | Every requirement linked to its check |
| [Excel report](results/inventory_report.xlsx) | Order advice for 4,060 products with live formulas |

Nine of ten requirements have passed. The last one, a screen that first-time users can read within a minute, is built and waiting for a try-out with three people.

## Run the app on your own computer

Needs Python 3.12. These commands are for Windows.

    python -m venv .venv
    .venv\Scripts\python -m pip install -r requirements.txt
    .venv\Scripts\python -m streamlit run app\app.py

## Run everything again

Download [Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii), put `online_retail_II.xlsx` in `data\raw`, create the folder `data\processed`, and run these files from `src` in this order:

`load_raw`, `clean_data`, `make_weekly`, `make_numbers`, `make_letters`, `choose_k`, `compare_methods`, `make_groups`, `backtest`, `usual_miss`, `practice`, `race`, `sensitivity`, `fair_practice`, `fair_practice_wide`, `charts`, `verify`, `advice`, `make_excel`

## Main limitations

- Delivery time, unit cost, order cost and holding rate are assumptions. They are in `config/assumptions.yaml`.
- The cost-based plan had the lowest stock cost but missed more sales in money terms.
- 652 products that were new in the test year were left out (18.8% of items).
- One shop and one test year. Another shop could give a different answer.

## Tools

Python, DuckDB (SQL), pandas, NumPy, scikit-learn, matplotlib, Streamlit, openpyxl, pytest, GitHub Actions

## Background

This is my independent rebuild of a two-person course project in Systems Design at the University of Florida. All code here is new, and I built it with help from an AI assistant (Claude).

Data: Chen, D. (2012). Online Retail II [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5CG6D. License: CC BY 4.0. Rows were removed as described in the results.