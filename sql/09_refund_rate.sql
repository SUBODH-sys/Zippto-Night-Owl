-- Zippto Night Owl | Q09
-- What is the refund rate (refunded GMV as % of GMV) for night and for day orders since launch?
-- Engine: DuckDB
-- Run 00_setup_views.sql first.

SELECT
    CASE
        WHEN is_night THEN 'Night'
        ELSE 'Day'
    END AS period,

    COUNT(*) AS total_orders,

    COUNT(*) FILTER (
        WHERE refund_paise > 0
    ) AS refunded_orders,

    SUM(gmv_paise) / 100.0 AS gross_gmv,

    SUM(refund_paise) / 100.0 AS refunded_gmv,

    SUM(net_gmv_paise) / 100.0 AS net_gmv,

    100.0 * SUM(refund_paise)
        / NULLIF(SUM(gmv_paise), 0)
        AS refund_rate_pct

FROM orders

WHERE is_post_launch

GROUP BY is_night

ORDER BY is_night DESC;
