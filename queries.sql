-- Window functions: the calculation is done over a "window" of related rows,
-- and every row is kept (unlike GROUP BY, which collapses rows).

-- Q1. Running total of sales per store
SELECT sale_date, store, sales,
       SUM(sales) OVER (PARTITION BY store ORDER BY sale_date) AS running_total
FROM daily_sales
ORDER BY store, sale_date;

-- Q2. 7-day moving average per store (current day and the 6 days before)
SELECT sale_date, store, sales,
       AVG(sales) OVER (PARTITION BY store ORDER BY sale_date
                        ROWS BETWEEN 6 PRECEDING AND CURRENT ROW) AS moving_avg_7d
FROM daily_sales
ORDER BY store, sale_date;

-- Q3. Day-over-day change with LAG
SELECT sale_date, store, sales,
       LAG(sales) OVER (PARTITION BY store ORDER BY sale_date) AS previous_day,
       sales - LAG(sales) OVER (PARTITION BY store ORDER BY sale_date) AS change_vs_previous_day
FROM daily_sales
ORDER BY store, sale_date;

-- Q4. Rank the stores on each day (1 = highest sales)
SELECT sale_date, store, sales,
       RANK() OVER (PARTITION BY sale_date ORDER BY sales DESC) AS rank_that_day
FROM daily_sales
ORDER BY sale_date, rank_that_day;

-- Q5. Best sales day of each store (ROW_NUMBER, then keep row 1)
WITH ranked AS (
  SELECT sale_date, store, sales,
         ROW_NUMBER() OVER (PARTITION BY store ORDER BY sales DESC, sale_date) AS rn
  FROM daily_sales
)
SELECT store, sale_date AS best_day, sales
FROM ranked
WHERE rn = 1
ORDER BY store;

-- Q6. Monthly sales per store and month-over-month change (CTE + LAG)
WITH monthly AS (
  SELECT store, strftime('%Y-%m', sale_date) AS month, SUM(sales) AS month_sales
  FROM daily_sales
  GROUP BY store, month
)
SELECT store, month, month_sales,
       LAG(month_sales) OVER (PARTITION BY store ORDER BY month) AS previous_month,
       ROUND(100.0 * (month_sales - LAG(month_sales) OVER (PARTITION BY store ORDER BY month))
             / LAG(month_sales) OVER (PARTITION BY store ORDER BY month), 1) AS mom_change_pct
FROM monthly
ORDER BY store, month;
