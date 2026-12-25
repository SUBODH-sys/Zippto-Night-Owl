-- Zippto Night Owl | Q04
-- What is the average order value (GMV) of night orders and of day orders since launch?
-- Engine: DuckDB
-- Run 00_setup_views.sql first.

SELECT
    CASE
        WHEN is_night THEN 'Night'
        ELSE 'Day'
    END AS period,

    COUNT(*) AS orders_count,

    AVG(gmv_paise) / 100.0 AS aov_inr

FROM orders

WHERE is_post_launch

GROUP BY is_night

ORDER BY is_night DESC;
