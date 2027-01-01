-- For each cancellation, find the sale it cancelled:
-- same customer, same product, same quantity, and the latest one before it.
CREATE OR REPLACE TABLE cancelled_originals AS
WITH cancellations AS (
    SELECT customer_id, stock_code, -quantity AS quantity, invoice_date,
           invoice_date < '2010-12-01' AS in_year_1
    FROM rejected_sales
    WHERE reject_reason = 'Cancellation' AND customer_id IS NOT NULL
),
sales AS (
    SELECT customer_id, stock_code, quantity, invoice_date,
           invoice_date < '2010-12-01' AS in_year_1,
           source_tab, source_row
    FROM clean_sales
    WHERE customer_id IS NOT NULL
    QUALIFY ROW_NUMBER() OVER (
        PARTITION BY customer_id, stock_code, quantity, invoice_date
        ORDER BY source_tab, source_row) = 1
)
SELECT DISTINCT s.source_tab, s.source_row
FROM cancellations c
ASOF JOIN sales s
    ON  c.customer_id = s.customer_id
    AND c.stock_code = s.stock_code
    AND c.quantity = s.quantity
    AND c.in_year_1 = s.in_year_1
    AND c.invoice_date >= s.invoice_date;

-- Move those sales from the clean pile to the rejected pile.
INSERT INTO rejected_sales
SELECT s.*, 'Sale was cancelled later'
FROM clean_sales s
SEMI JOIN cancelled_originals c
    ON s.source_tab = c.source_tab AND s.source_row = c.source_row;

DELETE FROM clean_sales s
USING cancelled_originals c
WHERE s.source_tab = c.source_tab AND s.source_row = c.source_row;