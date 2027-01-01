-- Year 1 as 52 full weeks, ending on 30 November 2010.
-- Every product gets a row for every week, even when it sold nothing.
CREATE OR REPLACE TABLE weekly_sales AS
WITH sold AS (
    SELECT stock_code,
           CAST(FLOOR(DATE_DIFF('day', DATE '2009-12-02', CAST(invoice_date AS DATE)) / 7) AS INTEGER) + 1 AS week,
           SUM(quantity) AS items
    FROM clean_sales
    WHERE invoice_date >= '2009-12-02' AND invoice_date < '2010-12-01'
    GROUP BY ALL
),
products AS (
    SELECT stock_code, MIN(week) AS first_week FROM sold GROUP BY stock_code
),
weeks AS (
    SELECT CAST(range AS INTEGER) AS week FROM range(1, 53)
)
SELECT p.stock_code,
       w.week,
       CAST(COALESCE(s.items, 0) AS BIGINT) AS items,
       w.week >= p.first_week AS after_first_sale
FROM products p
CROSS JOIN weeks w
LEFT JOIN sold s ON s.stock_code = p.stock_code AND s.week = w.week
ORDER BY p.stock_code, w.week;