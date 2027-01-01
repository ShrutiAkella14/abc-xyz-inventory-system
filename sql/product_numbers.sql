-- Two numbers for every product: money earned and jumpiness (CV).
CREATE OR REPLACE TABLE product_numbers AS
WITH year_1 AS (
    SELECT * FROM clean_sales
    WHERE invoice_date >= '2009-12-02' AND invoice_date < '2010-12-01'
),
names AS (
    -- The name used most often. If two names tie, take the first in the alphabet.
    SELECT stock_code, description AS name
    FROM year_1
    GROUP BY stock_code, description
    QUALIFY ROW_NUMBER() OVER (
        PARTITION BY stock_code ORDER BY COUNT(*) DESC, description) = 1
),
money AS (
    -- Exact decimals, so the order of adding cannot change the total.
    SELECT stock_code,
           CAST(SUM(CAST(quantity * price AS DECIMAL(18, 4))) AS DOUBLE) AS year_value
    FROM year_1
    GROUP BY stock_code
),
jumps AS (
    SELECT stock_code,
           COUNT(*) AS weeks_of_history,
           AVG(items) AS average_week,
           STDDEV_SAMP(items) AS usual_jump
    FROM weekly_sales
    WHERE after_first_sale
    GROUP BY stock_code
)
SELECT m.stock_code, n.name, m.year_value,
       j.weeks_of_history, j.average_week, j.usual_jump,
       j.usual_jump / j.average_week AS cv
FROM money m
JOIN names n ON n.stock_code = m.stock_code
JOIN jumps j ON j.stock_code = m.stock_code;