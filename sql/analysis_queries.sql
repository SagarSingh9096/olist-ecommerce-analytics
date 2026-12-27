-- Run these queries after loading the Olist CSV files into DuckDB.

-- Monthly product revenue for delivered orders.
SELECT
    DATE_TRUNC('month', o.order_purchase_timestamp) AS order_month,
    SUM(i.price) AS product_revenue,
    SUM(i.freight_value) AS freight_revenue,
    COUNT(DISTINCT o.order_id) AS delivered_orders
FROM orders o
JOIN order_items i ON o.order_id = i.order_id
WHERE o.order_status = 'delivered'
GROUP BY 1
ORDER BY 1;

-- Top product categories by revenue.
SELECT
    p.product_category_name,
    SUM(i.price) AS product_revenue,
    COUNT(DISTINCT i.order_id) AS unique_orders,
    COUNT(*) AS items_sold
FROM order_items i
JOIN products p ON i.product_id = p.product_id
JOIN orders o ON i.order_id = o.order_id
WHERE o.order_status = 'delivered'
GROUP BY 1
ORDER BY product_revenue DESC;

-- Repeat-purchase customers using the stable customer identifier.
SELECT
    c.customer_unique_id,
    COUNT(DISTINCT o.order_id) AS order_count,
    SUM(i.price + i.freight_value) AS total_order_value
FROM customers c
JOIN orders o ON c.customer_id = o.customer_id
JOIN order_items i ON o.order_id = i.order_id
WHERE o.order_status = 'delivered'
GROUP BY 1
HAVING COUNT(DISTINCT o.order_id) > 1
ORDER BY total_order_value DESC;

-- Delivery performance and customer reviews.
SELECT
    CASE
        WHEN o.order_delivered_customer_date > o.order_estimated_delivery_date THEN 'Late'
        ELSE 'On time'
    END AS delivery_status,
    AVG(r.review_score) AS average_review_score,
    COUNT(DISTINCT o.order_id) AS orders
FROM orders o
JOIN order_reviews r ON o.order_id = r.order_id
WHERE o.order_status = 'delivered'
  AND o.order_delivered_customer_date IS NOT NULL
GROUP BY 1;
