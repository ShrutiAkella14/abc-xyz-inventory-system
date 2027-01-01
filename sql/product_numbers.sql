-- Two numbers for every product: money earned and jumpiness (CV).
CREATE OR REPLACE TABLE product_numbers AS
WITH money AS (
    SELECT stock_code,
           MODE(description) AS name,
           SUM(quantity * price) AS year_value
    FROM clean_sales
    WHERE invoice_date >= '2009-12-02' AND invoice_date < '2010-12-01'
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
SELECT m.stock_code, m.name, m.year_value,
       j.weeks_of_history, j.average_week, j.usual_jump,
       j.usual_jump / j.average_week AS cv
FROM money m
JOIN jumps j ON j.stock_code = m.stock_code;