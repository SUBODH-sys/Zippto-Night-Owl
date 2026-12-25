-- Zippto Night Owl | Q05
-- What is the on-time % (delivered within the promised minutes) for night and for day orders since launch?
-- Engine: DuckDB
-- Run 00_setup_views.sql first.

SELECT
    CASE
        WHEN is_night THEN 'Night'
        ELSE 'Day'
    END AS period,

    COUNT(*) AS total_orders,

    COUNT(*) FILTER (
        WHERE delivered_minutes <= promised_minutes
    ) AS on_time_orders,

    COUNT(*) FILTER (
        WHERE delivered_minutes > promised_minutes
    ) AS late_orders,

    100.0 * COUNT(*) FILTER (
        WHERE delivered_minutes <= promised_minutes
    ) / COUNT(*) AS on_time_pct

FROM orders

WHERE is_post_launch

GROUP BY is_night

ORDER BY is_night DESC;
