-- Assumes a table named retail_sales with the CSV columns.
-- Net sales after discount
SELECT SUM(quantity * unit_price * (1 - discount_rate)) AS net_sales
FROM retail_sales;

-- Monthly sales trend (SQLite)
SELECT strftime('%Y-%m', order_date) AS sales_month,
       ROUND(SUM(quantity * unit_price * (1 - discount_rate)), 2) AS net_sales
FROM retail_sales
GROUP BY sales_month
ORDER BY sales_month;

-- Category performance
SELECT category,
       SUM(quantity) AS units_sold,
       ROUND(SUM(quantity * unit_price * (1 - discount_rate)), 2) AS net_sales
FROM retail_sales
GROUP BY category
ORDER BY net_sales DESC;

-- City performance
SELECT city,
       COUNT(DISTINCT order_id) AS orders,
       ROUND(SUM(quantity * unit_price * (1 - discount_rate)), 2) AS net_sales
FROM retail_sales
GROUP BY city
ORDER BY net_sales DESC;
