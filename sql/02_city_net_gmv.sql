-- Zippto Night Owl | Q02
-- What is the net GMV (GMV minus refunds) by city since launch? Rank the cities.
-- Engine: DuckDB
-- Run 00_setup_views.sql first.

WITH totals AS (

    SELECT
        city_clean,

        SUM(gmv_paise - refund_paise)
            AS net_paise

    FROM orders

    WHERE is_post_launch

    GROUP BY city_clean
)

SELECT
    RANK() OVER (
        ORDER BY net_paise DESC
    ) AS city_rank,

    city_clean,

    net_paise / 100.0 AS net_gmv_inr

FROM totals

ORDER BY
    city_rank,
    city_clean;
