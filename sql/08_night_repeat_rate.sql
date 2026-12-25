-- Zippto Night Owl | Q08
-- What is the night repeat rate: of customers with at least one night order since launch, what % placed 2 or more?
-- Engine: DuckDB
-- Run 00_setup_views.sql first.

WITH customer_night_orders AS (

    SELECT
        customer_id,

        COUNT(*) AS night_orders

    FROM orders

    WHERE is_post_launch
        AND is_night
        AND customer_id IS NOT NULL

    GROUP BY customer_id
)

SELECT
    COUNT(*) AS total_night_customers,

    COUNT(*) FILTER (
        WHERE night_orders = 1
    ) AS one_time_customers,

    COUNT(*) FILTER (
        WHERE night_orders >= 2
    ) AS repeat_customers,

    SUM(night_orders) AS total_night_orders,

    AVG(night_orders) AS avg_orders_per_customer,

    100.0 * COUNT(*) FILTER (
        WHERE night_orders >= 2
    ) / NULLIF(COUNT(*), 0)
        AS repeat_rate_pct

FROM customer_night_orders;
