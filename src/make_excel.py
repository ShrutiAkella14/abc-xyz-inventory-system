"""Phase 10, step 1: write the Excel report."""
import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Font, PatternFill

from advice import ADVICE_DATE, ONE_DIAL, WEEKS_TO_LAST, order_advice
from features import DATABASE
from plans import settings

ROOT = DATABASE.parents[2]
REPORT = ROOT / "results" / "inventory_report.xlsx"
HEAD, INPUT = PatternFill("solid", fgColor="1B64BE"), PatternFill("solid", fgColor="FFFF00")
book = Workbook()


def sheet(name, headers, widths, first=False):
    page = book.active if first else book.create_sheet()
    page.title = name
    page.append(headers)
    for cell, width in zip(page[1], widths):
        cell.font, cell.fill = Font(name="Arial", bold=True, color="FFFFFF"), HEAD
        cell.alignment = Alignment(wrap_text=True, vertical="center")
        page.column_dimensions[cell.column_letter].width = width
    page.freeze_panes = "A2"
    return page


def finish(page, formats=None):
    for row in page.iter_rows(min_row=2):
        for cell in row:
            cell.font = Font(name="Arial", size=10, color=cell.font.color)
            if formats and cell.column_letter in formats:
                cell.number_format = formats[cell.column_letter]


# 1. Read me
page = sheet("Read me", ["ABC-XYZ inventory report"], [110], first=True)
for line in [
    "QUESTION: does ABC-XYZ lower inventory cost compared with simpler policies at the same fill rate?",
    "ANSWER: not in this simulation. See the Race sheet.",
    "",
    "HOW TO USE: open 'Order advice', find a product, and type what you have in the yellow columns.",
    "'Order today' then shows how many to order. 0 means wait.",
    "Example: if 'When to order' is 26, 'How much' is 50 and you have 12 with nothing on the way, order 26 + 50 - 12 = 64.",
    "",
    f"Advice date: {ADVICE_DATE}. It uses sales from 2 December 2009 to 30 November 2010.",
    "Yellow cells are for you to change. On the Assumptions sheet they are our guesses, not facts from the shop.",
    "All costs are simulated. They are not savings.",
    "Data: Chen, D. (2012). Online Retail II. UCI Machine Learning Repository. doi.org/10.24432/C5CG6D (CC BY 4.0).",
]:
    page.append([line])
finish(page)

# 2. Assumptions, used by the formulas on the next sheet
page = sheet("Assumptions", ["Assumption", "Value", "What it means"], [30, 12, 80])
for row in [
    ("Weeks the stock must last", WEEKS_TO_LAST, "2 weeks of delivery + 1 week between checks. Fixed: the usual miss was measured for 3 weeks."),
    ("Safety dial", ONE_DIAL, "Higher = more extra stock. Learned from year 1 for a 95% fill rate."),
    ("Unit cost share", settings["unit_cost_share"], "What the shop pays, as a share of the selling price"),
    ("Order cost (£)", settings["order_cost_gbp"], "Cost of placing one order for one product"),
    ("Holding rate per year", settings["holding_rate_per_year"], "Cost of keeping stock for a year, as a share of its value"),
    ("Largest order (weeks)", settings["max_order_weeks"], "Never order more than this many weeks of sales"),
]:
    page.append(row)
finish(page)
for row in range(3, 8):
    page[f"B{row}"].fill, page[f"B{row}"].font = INPUT, Font(name="Arial", size=10, color="0000FF")
page["B4"].number_format = page["B6"].number_format = "0%"
page["B5"].number_format = "£0.00"

# 3. Order advice, with live formulas
advice = order_advice()
page = sheet("Order advice", ["Code", "Product", "ABC", "XYZ", "Average price (£)", "Sells per week",
                              "Usual miss (3 weeks)", "When to order (items left)", "How much to order",
                              "Stock on hand", "Already on the way", "Order today"],
             [11, 42, 7, 7, 12, 11, 13, 14, 12, 11, 12, 11])
for r, p in enumerate(advice.itertuples(), start=2):
    page.append([
        p.code, p.name, p.abc, p.xyz, p.price, p.guess_per_week, p.usual_miss,
        f"=IF(F{r}<=0,0,ROUNDUP(ROUND(F{r}*Assumptions!$B$2+G{r}*Assumptions!$B$3,6),0))",
        f"=IF(F{r}<=0,0,MAX(1,ROUNDUP(ROUND(MIN(SQRT(2*F{r}*52*Assumptions!$B$5/"
        f"(E{r}*Assumptions!$B$4*Assumptions!$B$6)),F{r}*Assumptions!$B$7),6),0)))",
        None, None,
        f'=IF(J{r}="","",IF(AND(I{r}>0,J{r}+K{r}<=H{r}),H{r}+I{r}-J{r}-K{r},0))',
    ])
    page[f"J{r}"].fill = page[f"K{r}"].fill = INPUT
finish(page, {"A": "@", "E": "£#,##0.00", "F": "#,##0.0", "G": "#,##0.0", "H": "#,##0", "I": "#,##0",
              "J": "#,##0", "K": "#,##0", "L": "#,##0"})
page.freeze_panes = "C2"
page.auto_filter.ref = f"A1:L{len(advice) + 1}"

# 4. The race
race = pd.read_csv(ROOT / "results" / "race.csv").sort_values("total")
base = list(race["plan"]).index("One dial") + 2
page = sheet("Race", ["Plan", "Fill rate", "Keeping stock (£)", "Ordering (£)", "Total simulated cost (£)",
                      "Compared with One dial", "Missed sales (£)"], [16, 11, 17, 14, 18, 16, 16])
for r, p in enumerate(race.itertuples(), start=2):
    page.append([p.plan, p.fill_rate, p.keeping, p.ordering, f"=C{r}+D{r}", f"=E{r}/$E${base}-1", p.missed_sales])
finish(page, {"B": "0.0%", "C": "#,##0", "D": "#,##0", "E": "#,##0", "F": "+0.0%;-0.0%;-", "G": "#,##0"})
chart = BarChart()
chart.type, chart.style, chart.legend = "bar", 10, None
chart.title, chart.height, chart.width = "Total simulated cost (£), year 2", 8, 18
chart.add_data(Reference(page, min_col=5, min_row=2, max_row=len(race) + 1))
chart.set_categories(Reference(page, min_col=1, min_row=2, max_row=len(race) + 1))
chart.roundedCorners, chart.title.overlay = False, False
chart.x_axis.delete = chart.y_axis.delete = False
chart.x_axis.scaling.orientation = "maxMin"
chart.y_axis.scaling.min, chart.y_axis.number_format = 0, "#,##0"
chart.gapWidth = 60
chart.series[0].graphicalProperties.solidFill = "257DE0"
page.add_chart(chart, "A10")

# 5. Changed assumptions
runs = pd.read_csv(ROOT / "results" / "sensitivity.csv")
order = list(dict.fromkeys(runs["scenario"]))
runs = runs.pivot(index="scenario", columns="plan", values="total").loc[order]
plans = ["One dial", "ABC", "ABC-XYZ", "K-Means", "Cost-based"]
page = sheet("Changed assumptions", ["Test"] + [f"{p} (£)" for p in plans] + ["ABC-XYZ compared with One dial"],
             [24, 14, 14, 14, 14, 16, 20])
for r, (name, row) in enumerate(runs.iterrows(), start=2):
    page.append([name] + [row[p] for p in plans] + [f"=D{r}/B{r}-1"])
finish(page, {**{c: "#,##0" for c in "BCDEF"}, "G": "+0.0%;-0.0%;-"})

# 6. Proof table, copied from docs/4_proof.md
page = sheet("Proof", ["ID", "Requirement", "Result", "Evidence", "Where it is checked"], [10, 34, 10, 78, 26])
for line in (ROOT / "docs" / "4_proof.md").read_text(encoding="utf-8").splitlines():
    if line.startswith("| REQ"):
        page.append([part.strip().strip("`") for part in line.strip("|").split("|")])
finish(page)

book.save(REPORT)
print(f"Saved results/{REPORT.name}: {len(advice):,} products, {len(book.sheetnames)} sheets")