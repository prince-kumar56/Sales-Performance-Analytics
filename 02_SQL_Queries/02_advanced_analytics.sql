-- ========================================================
-- ADVANCED SALES PERFORMANCE ANALYTICS
-- ========================================================
-- This file contains advanced SQL queries designed to analyze 
-- Sales Performance, Regional Trends, Product Profitability, 
-- and Customer Behaviour using Window Functions, CTEs, and Joins.
-- ========================================================

-- 1. MONTH-OVER-MONTH (MoM) SALES & PROFIT GROWTH
-- Shows month-by-month changes in revenue and profitability to detect seasonal trends.
WITH MonthlySales AS (
    SELECT 
        strftime('%Y', order_date) AS sales_year,
        strftime('%m', order_date) AS sales_month,
        ROUND(SUM(sales), 2) AS total_sales,
        ROUND(SUM(profit), 2) AS total_profit
    FROM superstore
    GROUP BY sales_year, sales_month
)
SELECT 
    sales_year || '-' || sales_month AS period,
    total_sales,
    LAG(total_sales) OVER (ORDER BY sales_year, sales_month) AS prev_month_sales,
    ROUND(((total_sales - LAG(total_sales) OVER (ORDER BY sales_year, sales_month)) / LAG(total_sales) OVER (ORDER BY sales_year, sales_month)) * 100, 2) AS mom_sales_growth_pct,
    total_profit,
    ROUND(total_profit / total_sales * 100, 2) AS profit_margin_pct
FROM MonthlySales
ORDER BY period;


-- 2. YEAR-OVER-YEAR (YoY) PRODUCT CATEGORY ANALYSIS
-- Compares Category performance between 2017 and 2018.
WITH YearlyCategory AS (
    SELECT 
        category,
        SUM(CASE WHEN strftime('%Y', order_date) = '2017' THEN sales ELSE 0 END) AS sales_2017,
        SUM(CASE WHEN strftime('%Y', order_date) = '2018' THEN sales ELSE 0 END) AS sales_2018,
        SUM(CASE WHEN strftime('%Y', order_date) = '2017' THEN profit ELSE 0 END) AS profit_2017,
        SUM(CASE WHEN strftime('%Y', order_date) = '2018' THEN profit ELSE 0 END) AS profit_2018
    FROM superstore
    GROUP BY category
)
SELECT 
    category,
    ROUND(sales_2017, 2) AS sales_2017,
    ROUND(sales_2018, 2) AS sales_2018,
    ROUND(((sales_2018 - sales_2017) / sales_2017) * 100, 2) AS sales_growth_pct,
    ROUND(profit_2017, 2) AS profit_2017,
    ROUND(profit_2018, 2) AS profit_2018,
    ROUND(((profit_2018 - profit_2017) / profit_2017) * 100, 2) AS profit_growth_pct
FROM YearlyCategory;


-- 3. REGIONAL RUNNING TOTALS (CUMULATIVE REVENUE)
-- Computes the running total of sales over time partitioned by region.
SELECT 
    order_date,
    region,
    ROUND(sales, 2) AS sales,
    ROUND(SUM(sales) OVER (PARTITION BY region ORDER BY order_date ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW), 2) AS cumulative_sales
FROM superstore
ORDER BY region, order_date
LIMIT 50;


-- 4. TOP 5 PERFORMING PRODUCTS PER SUB-CATEGORY
-- Uses DENSE_RANK() to identify top revenue-generating products in each sub-category.
WITH ProductRankings AS (
    SELECT 
        sub_category,
        product_name,
        ROUND(SUM(sales), 2) AS total_sales,
        ROUND(SUM(profit), 2) AS total_profit,
        DENSE_RANK() OVER (PARTITION BY sub_category ORDER BY SUM(sales) DESC) AS rank
    FROM superstore
    GROUP BY sub_category, product_name
)
SELECT 
    sub_category,
    product_name,
    total_sales,
    total_profit,
    rank
FROM ProductRankings
WHERE rank <= 5
ORDER BY sub_category, rank;


-- 5. RFM CUSTOMER SEGMENTATION
-- Segments customers into RFM tiers (Recency, Frequency, Monetary) to identify top buyers and at-risk groups.
-- SQLite does not have NTILE(), so we calculate percentile scores or simple thresholds.
WITH CustomerMetrics AS (
    SELECT 
        customer_id,
        customer_name,
        -- Recency: Days since last order relative to the maximum date in dataset (2018-12-30)
        (julianday('2018-12-30') - julianday(MAX(order_date))) AS recency_days,
        -- Frequency: Total distinct order count
        COUNT(DISTINCT order_id) AS frequency,
        -- Monetary: Total sales value
        SUM(sales) AS monetary
    FROM superstore
    GROUP BY customer_id, customer_name
),
RFMScores AS (
    SELECT 
        customer_id,
        customer_name,
        recency_days,
        frequency,
        monetary,
        -- Assign scores 1-5 (5 is best) based on standard superstore distribution thresholds
        CASE WHEN recency_days <= 30 THEN 5
             WHEN recency_days <= 90 THEN 4
             WHEN recency_days <= 180 THEN 3
             WHEN recency_days <= 365 THEN 2
             ELSE 1 END AS r_score,
        CASE WHEN frequency >= 15 THEN 5
             WHEN frequency >= 10 THEN 4
             WHEN frequency >= 6  THEN 3
             WHEN frequency >= 3  THEN 2
             ELSE 1 END AS f_score,
        CASE WHEN monetary >= 5000 THEN 5
             WHEN monetary >= 2500 THEN 4
             WHEN monetary >= 1000 THEN 3
             WHEN monetary >= 500  THEN 2
             ELSE 1 END AS m_score
    FROM CustomerMetrics
)
SELECT 
    customer_id,
    customer_name,
    ROUND(recency_days, 0) AS recency_days,
    frequency,
    ROUND(monetary, 2) AS monetary,
    r_score || f_score || m_score AS rfm_cell,
    CASE WHEN r_score >= 4 AND f_score >= 4 AND m_score >= 4 THEN 'Champions'
         WHEN r_score >= 3 AND f_score >= 3 AND m_score >= 3 THEN 'Loyal Customers'
         WHEN r_score >= 4 AND f_score <= 2 THEN 'New / Promising'
         WHEN r_score <= 2 AND f_score >= 3 THEN 'At-Risk / Needs Attention'
         ELSE 'Hibernating / Lost' END AS customer_segment
FROM RFMScores
ORDER BY monetary DESC
LIMIT 50;
