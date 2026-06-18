-- 1. How many total rows/transactions are in our dataset?
SELECT COUNT(*) AS total_transactions
FROM superstore;

-- 2. What is the date range of our sales data? 
-- The dates are now formatted as YYYY-MM-DD, so MIN and MAX will return correct chronological results.
SELECT MIN(order_date) AS first_sale_date, MAX(order_date) AS last_sale_date
FROM superstore;

-- 3. How many unique customers do we have?
SELECT COUNT(DISTINCT customer_id) AS total_unique_customers
FROM superstore;