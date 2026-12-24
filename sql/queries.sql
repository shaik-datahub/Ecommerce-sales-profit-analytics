-- name: kpis
SELECT ROUND(SUM(sales)) AS revenue, ROUND(SUM(profit)) AS profit,
       COUNT(*) AS orders, ROUND(AVG(sales)) AS avg_order_value,
       ROUND(100.0 * SUM(profit) / SUM(sales), 2) AS margin_pct
FROM v_sales;

-- name: yearly_sales
SELECT SUBSTR(order_date, 1, 4) AS year, ROUND(SUM(sales)) AS revenue,
       ROUND(SUM(profit)) AS profit
FROM v_sales GROUP BY year ORDER BY year;

-- name: category_performance
SELECT category, ROUND(SUM(sales)) AS revenue, ROUND(SUM(profit)) AS profit,
       ROUND(100.0 * SUM(profit) / SUM(sales), 2) AS margin_pct
FROM v_sales GROUP BY category ORDER BY revenue DESC;

-- name: discount_impact
SELECT discount, COUNT(*) AS orders, ROUND(SUM(profit)) AS profit,
       ROUND(100.0 * SUM(profit) / SUM(sales), 2) AS margin_pct
FROM v_sales GROUP BY discount ORDER BY discount;

-- name: region_performance
SELECT region, ROUND(SUM(sales)) AS revenue, ROUND(SUM(profit)) AS profit
FROM v_sales GROUP BY region ORDER BY revenue DESC;

-- name: top_10_products
SELECT product_name, ROUND(SUM(sales)) AS revenue,
       RANK() OVER (ORDER BY SUM(sales) DESC) AS sales_rank
FROM v_sales GROUP BY product_name ORDER BY sales_rank LIMIT 10;

-- name: repeat_customers
WITH c AS (SELECT customer_id, COUNT(*) AS n FROM v_sales GROUP BY customer_id)
SELECT COUNT(*) AS customers, SUM(n > 1) AS repeat_customers,
       ROUND(100.0 * SUM(n > 1) / COUNT(*), 2) AS repeat_pct
FROM c;

-- name: monthly_growth
WITH m AS (SELECT SUBSTR(order_date, 1, 7) AS month, SUM(sales) AS revenue
           FROM v_sales GROUP BY month)
SELECT month, ROUND(revenue) AS revenue,
       ROUND(100.0 * (revenue / LAG(revenue) OVER (ORDER BY month) - 1), 2) AS mom_growth_pct,
       ROUND(SUM(revenue) OVER (ORDER BY month)) AS running_total
FROM m ORDER BY month;

-- name: return_rate_by_category
SELECT category,
       COUNT(*) AS total_orders,
       SUM(status = 'Returned') AS returned_orders,
       ROUND(100.0 * SUM(status = 'Returned') / COUNT(*), 2) AS return_rate_pct
FROM sales
GROUP BY category
ORDER BY return_rate_pct DESC;
