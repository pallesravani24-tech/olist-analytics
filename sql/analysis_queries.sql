-- =============================================
-- OLIST ANALYTICS SQL QUERIES
-- =============================================

-- 1. OVERALL KPI SUMMARY
SELECT
    COUNT(DISTINCT order_id)                    AS total_orders,
    ROUND(SUM(order_revenue), 2)                AS total_revenue,
    ROUND(AVG(order_revenue), 2)                AS avg_order_value,
    ROUND(AVG(is_late) * 100, 1)                AS late_delivery_pct,
    ROUND(AVG(delivery_days), 1)                AS avg_delivery_days,
    ROUND(AVG(review_score), 2)                 AS avg_review_score,
    COUNT(DISTINCT customer_id)                 AS unique_customers,
    COUNT(DISTINCT seller_id)                   AS active_sellers
FROM master
WHERE order_status IN ('delivered','shipped');

-- 2. MONTHLY REVENUE TREND
SELECT
    order_year_month,
    COUNT(DISTINCT order_id)        AS orders,
    ROUND(SUM(order_revenue), 2)    AS revenue,
    ROUND(AVG(order_revenue), 2)    AS avg_order_value,
    ROUND(AVG(review_score), 2)     AS avg_review_score
FROM master
WHERE order_status IN ('delivered','shipped','processing')
GROUP BY order_year_month
ORDER BY order_year_month;

-- 3. TOP 10 CATEGORIES BY REVENUE
SELECT
    product_category_name_english   AS category,
    COUNT(DISTINCT order_id)        AS orders,
    ROUND(SUM(order_revenue), 2)    AS revenue,
    ROUND(AVG(order_revenue), 2)    AS avg_order_value,
    ROUND(AVG(review_score), 2)     AS avg_review_score
FROM master
WHERE order_status IN ('delivered','shipped')
GROUP BY category
ORDER BY revenue DESC
LIMIT 10;

-- 4. ORDERS BY CUSTOMER STATE
SELECT
    customer_state,
    COUNT(DISTINCT order_id)        AS orders,
    ROUND(SUM(order_revenue), 2)    AS revenue,
    ROUND(AVG(order_revenue), 2)    AS avg_order_value,
    ROUND(AVG(review_score), 2)     AS avg_review_score
FROM master
WHERE order_status IN ('delivered','shipped')
GROUP BY customer_state
ORDER BY orders DESC;

-- 5. PAYMENT TYPE DISTRIBUTION
SELECT
    payment_type,
    COUNT(*)                        AS order_count,
    ROUND(COUNT(*) * 100.0 /
        SUM(COUNT(*)) OVER(), 1)    AS pct_of_orders,
    ROUND(AVG(payment_value), 2)    AS avg_payment_value,
    ROUND(AVG(payment_installments),1) AS avg_installments
FROM master
WHERE payment_type IS NOT NULL
GROUP BY payment_type
ORDER BY order_count DESC;

-- 6. LATE DELIVERY RATE BY SELLER STATE
SELECT
    seller_state,
    COUNT(DISTINCT order_id)            AS orders,
    ROUND(AVG(is_late) * 100, 1)        AS late_pct,
    ROUND(AVG(delivery_days), 1)        AS avg_delivery_days
FROM master
WHERE order_status = 'delivered'
AND seller_state IS NOT NULL
GROUP BY seller_state
HAVING orders >= 100
ORDER BY late_pct DESC;

-- 7. DELIVERY DELAY VS REVIEW SCORE
SELECT
    CASE
        WHEN is_late = 0 THEN 'On Time'
        WHEN delay_days <= 3 THEN 'Late 1-3 Days'
        WHEN delay_days <= 7 THEN 'Late 4-7 Days'
        ELSE 'Late 8+ Days'
    END                             AS delivery_bucket,
    COUNT(*)                        AS orders,
    ROUND(AVG(review_score), 2)     AS avg_review_score,
    ROUND(SUM(CASE WHEN review_score <= 2
        THEN 1 ELSE 0 END) * 100.0
        / COUNT(*), 1)              AS low_score_pct
FROM master
WHERE order_status = 'delivered'
AND review_score IS NOT NULL
GROUP BY delivery_bucket
ORDER BY avg_review_score DESC;

-- 8. QUARTERLY GROWTH
SELECT
    order_year || '-Q' ||
    order_quarter                   AS period,
    COUNT(DISTINCT order_id)        AS orders,
    ROUND(SUM(order_revenue), 2)    AS revenue,
    ROUND(AVG(review_score), 2)     AS avg_review_score
FROM master
WHERE order_status IN ('delivered','shipped','processing')
GROUP BY period
ORDER BY period;

-- 9. REVIEW SCORE DISTRIBUTION
SELECT
    review_score,
    COUNT(*)                        AS count,
    ROUND(COUNT(*) * 100.0 /
        SUM(COUNT(*)) OVER(), 1)    AS percentage
FROM master
WHERE review_score IS NOT NULL
GROUP BY review_score
ORDER BY review_score;

-- 10. TOP 10 SELLERS BY REVENUE
SELECT
    seller_id,
    seller_state,
    COUNT(DISTINCT order_id)        AS orders,
    ROUND(SUM(order_revenue), 2)    AS revenue,
    ROUND(AVG(review_score), 2)     AS avg_review_score,
    ROUND(AVG(is_late) * 100, 1)    AS late_pct
FROM master
WHERE order_status IN ('delivered','shipped')
GROUP BY seller_id, seller_state
HAVING orders >= 20
ORDER BY revenue DESC
LIMIT 10;