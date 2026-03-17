-- ============================================================
-- WEEK 1 — SQL FOUNDATIONS
-- Dataset: E-Commerce Orders (Pakistan)
-- Table: ecommerce_orders
-- ============================================================


-- ============================================================
-- PROBLEM 1 — SELECT, WHERE, ORDER BY, LIMIT
-- ============================================================

-- 1.1 Preview all data
SELECT *
FROM ecommerce_orders
LIMIT 10;


-- 1.2 Select specific columns only
SELECT order_id, order_date, city, province, category, total_amount, status
FROM ecommerce_orders
LIMIT 10;


-- 1.3 Filter to delivered orders only
SELECT order_id, city, province, category, total_amount
FROM ecommerce_orders
WHERE status = 'Delivered'
LIMIT 15;


-- 1.4 Filter by province AND category together
SELECT order_id, city, product_name, quantity, total_amount
FROM ecommerce_orders
WHERE province = 'Punjab'
  AND category = 'Electronics'
LIMIT 15;


-- 1.5 Find high value orders sorted highest first
SELECT order_id, city, province, product_name, total_amount
FROM ecommerce_orders
WHERE total_amount > 50000
ORDER BY total_amount DESC;


-- 1.6 Filter multiple provinces using IN
SELECT order_id, city, province, category, total_amount
FROM ecommerce_orders
WHERE province IN ('Sindh', 'Punjab', 'KPK')
  AND status = 'Delivered'
ORDER BY total_amount DESC
LIMIT 20;


-- 1.7 Filter by price range using BETWEEN
SELECT order_id, product_name, category, total_amount, order_date
FROM ecommerce_orders
WHERE total_amount BETWEEN 10000 AND 50000
ORDER BY total_amount DESC;


-- 1.8 Search product names using LIKE
SELECT order_id, product_name, category, total_amount
FROM ecommerce_orders
WHERE product_name LIKE '%Samsung%'
ORDER BY total_amount DESC;


-- ============================================================
-- PROBLEM 2 — GROUP BY, COUNT, SUM, AVG, HAVING, CASE WHEN
-- ============================================================

-- 2.1 Total orders per province
SELECT province, COUNT(*) AS total_orders
FROM ecommerce_orders
GROUP BY province
ORDER BY total_orders DESC;


-- 2.2 Total revenue per province (delivered orders only)
SELECT
    province,
    COUNT(*)                             AS total_orders,
    SUM(total_amount)                    AS total_revenue,
    ROUND(AVG(total_amount)::numeric, 0) AS avg_order_value
FROM ecommerce_orders
WHERE status = 'Delivered'
GROUP BY province
ORDER BY total_revenue DESC;


-- 2.3 Revenue and units sold per category
SELECT
    category,
    COUNT(*)                             AS total_orders,
    SUM(total_amount)                    AS total_revenue,
    ROUND(AVG(unit_price)::numeric, 0)   AS avg_unit_price,
    SUM(quantity)                        AS total_units_sold
FROM ecommerce_orders
WHERE status = 'Delivered'
GROUP BY category
ORDER BY total_revenue DESC;


-- 2.4 Cities with total revenue above 500,000 (HAVING)
SELECT
    city,
    COUNT(*)          AS total_orders,
    SUM(total_amount) AS total_revenue
FROM ecommerce_orders
WHERE status = 'Delivered'
GROUP BY city
HAVING SUM(total_amount) > 500000
ORDER BY total_revenue DESC;


-- 2.5 Full breakdown by province and category
SELECT
    province,
    category,
    COUNT(*)                             AS total_orders,
    SUM(total_amount)                    AS total_revenue,
    ROUND(AVG(total_amount)::numeric, 0) AS avg_order_value,
    SUM(quantity)                        AS units_sold,
    COUNT(CASE WHEN is_repeat_customer = true THEN 1 END) AS repeat_customers
FROM ecommerce_orders
WHERE status = 'Delivered'
GROUP BY province, category
ORDER BY province, total_revenue DESC;


-- 2.6 Payment method breakdown
SELECT
    payment_method,
    COUNT(*)                             AS total_orders,
    SUM(total_amount)                    AS total_revenue,
    ROUND(AVG(total_amount)::numeric, 0) AS avg_order_value
FROM ecommerce_orders
WHERE status = 'Delivered'
GROUP BY payment_method
ORDER BY total_orders DESC;


-- 2.7 Monthly order volume and revenue trend
SELECT
    TO_CHAR(order_date, 'YYYY-MM') AS month,
    COUNT(*)                        AS total_orders,
    SUM(total_amount)               AS total_revenue
FROM ecommerce_orders
WHERE status = 'Delivered'
GROUP BY TO_CHAR(order_date, 'YYYY-MM')
ORDER BY month ASC;


-- 2.8 Repeat vs new customer revenue comparison
SELECT
    is_repeat_customer,
    COUNT(*)                             AS total_orders,
    SUM(total_amount)                    AS total_revenue,
    ROUND(AVG(total_amount)::numeric, 0) AS avg_order_value
FROM ecommerce_orders
WHERE status = 'Delivered'
GROUP BY is_repeat_customer
ORDER BY total_revenue DESC;


-- 2.9 Order status breakdown with percentages (window function preview)
SELECT
    status,
    COUNT(*) AS total_orders,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER(), 1) AS percentage
FROM ecommerce_orders
GROUP BY status
ORDER BY total_orders DESC;


-- 2.10 Customer age group analysis (CASE WHEN binning)
SELECT
    CASE
        WHEN customer_age BETWEEN 18 AND 25 THEN '18-25'
        WHEN customer_age BETWEEN 26 AND 35 THEN '26-35'
        WHEN customer_age BETWEEN 36 AND 45 THEN '36-45'
        ELSE '46+'
    END                                  AS age_group,
    COUNT(*)                             AS total_orders,
    SUM(total_amount)                    AS total_revenue,
    ROUND(AVG(total_amount)::numeric, 0) AS avg_order_value
FROM ecommerce_orders
WHERE status = 'Delivered'
GROUP BY
    CASE
        WHEN customer_age BETWEEN 18 AND 25 THEN '18-25'
        WHEN customer_age BETWEEN 26 AND 35 THEN '26-35'
        WHEN customer_age BETWEEN 36 AND 45 THEN '36-45'
        ELSE '46+'
    END
ORDER BY total_revenue DESC;


-- ============================================================
-- COMBINED — All insights in one summary query
-- ============================================================

WITH monthly AS (
    SELECT
        TO_CHAR(order_date, 'YYYY-MM') AS month,
        COUNT(*)                        AS monthly_orders,
        SUM(total_amount)               AS monthly_revenue
    FROM ecommerce_orders
    WHERE status = 'Delivered'
    GROUP BY TO_CHAR(order_date, 'YYYY-MM')
),
province_summary AS (
    SELECT
        province,
        COUNT(*)          AS total_orders,
        SUM(total_amount) AS total_revenue,
        ROUND(AVG(total_amount)::numeric, 0) AS avg_order_value
    FROM ecommerce_orders
    WHERE status = 'Delivered'
    GROUP BY province
)
SELECT
    p.province,
    p.total_orders,
    p.total_revenue,
    p.avg_order_value,
    RANK() OVER (ORDER BY p.total_revenue DESC) AS revenue_rank
FROM province_summary p
ORDER BY revenue_rank;