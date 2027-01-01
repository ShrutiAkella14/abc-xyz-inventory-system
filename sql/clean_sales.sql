-- Give every raw row a reject reason. No reason (NULL) means we keep it.
-- The rules are checked from top to bottom, and the first match wins.
CREATE OR REPLACE TABLE labelled_sales AS
SELECT
    * REPLACE (UPPER(TRIM(stock_code)) AS stock_code),
    CASE
        WHEN source_tab = 'Year 2009-2010' AND invoice_date >= '2010-12-01'
            THEN 'Repeated in both tabs'
        WHEN invoice ILIKE 'C%'
            THEN 'Cancellation'
        WHEN NOT regexp_matches(UPPER(TRIM(stock_code)), '^([0-9]{5}|DCGS|PADS$|SP1002$)')
            THEN 'Not a product'
        WHEN price <= 0
            THEN 'Price is zero or less'
        WHEN quantity <= 0
            THEN 'Quantity is zero or less'
    END AS reject_reason
FROM raw_sales;

-- Split the rows into two tables: rejected and clean.
CREATE OR REPLACE TABLE rejected_sales AS
SELECT * FROM labelled_sales WHERE reject_reason IS NOT NULL;

CREATE OR REPLACE TABLE clean_sales AS
SELECT * EXCLUDE (reject_reason) FROM labelled_sales WHERE reject_reason IS NULL;