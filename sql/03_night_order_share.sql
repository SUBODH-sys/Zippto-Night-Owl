-- Zippto Night Owl | Q03
-- What share of orders since launch are night orders (%)?
-- Engine: DuckDB
-- Run 00_setup_views.sql first.

SELECT
    COUNT(*) AS total_orders,

    COUNT(*) FILTER (
        WHERE is_night
    ) AS night_orders,

    100.0 * COUNT(*) FILTER (
        WHERE is_night
    ) / COUNT(*) AS night_share_pct

FROM orders

WHERE is_post_launch;
