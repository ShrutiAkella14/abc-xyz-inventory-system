-- Give every product one ABC letter and one XYZ letter.
CREATE OR REPLACE TABLE product_letters AS
WITH running AS (
    SELECT *,
           COALESCE(SUM(year_value) OVER (
               ORDER BY year_value DESC, stock_code
               ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING), 0)
           / SUM(year_value) OVER () AS share_before
    FROM product_numbers
)
SELECT * EXCLUDE (share_before),
       CASE WHEN share_before < $a_share THEN 'A'
            WHEN share_before < $b_share THEN 'B'
            ELSE 'C' END AS abc,
       CASE WHEN weeks_of_history < $min_weeks THEN 'Z'
            WHEN cv <= $x_max_cv THEN 'X'
            WHEN cv <= $y_max_cv THEN 'Y'
            ELSE 'Z' END AS xyz
FROM running;