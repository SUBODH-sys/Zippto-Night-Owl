-- Zippto Night Owl | Q07
-- Which city has the most negative contribution margin per night order?
-- Engine: DuckDB
-- Run 00_setup_views.sql first.

WITH city_orders AS (

    SELECT
        o.city_clean,

        COUNT(*) AS night_orders,

        SUM(
            ((o.gmv_paise - o.discount_paise) / 100.0)
            * 0.22
            + o.delivery_fee
            - r.rider_cost_per_order
            - 7.0
        ) AS cm_before_fixed

    FROM orders AS o

    LEFT JOIN rider_cost AS r
        ON o.order_hour = r.hour

    WHERE o.is_post_launch
        AND o.is_night

    GROUP BY o.city_clean
),

city_costs AS (

    SELECT
        city_clean,

        SUM(night_store_cost) AS total_fixed_cost

    FROM store_nights

    GROUP BY city_clean
),

city_contribution AS (

    SELECT
        c.city_clean,
        o.night_orders,
        c.total_fixed_cost,

        o.cm_before_fixed
            - c.total_fixed_cost
            AS total_contribution,

        (
            o.cm_before_fixed
            - c.total_fixed_cost
        ) / NULLIF(o.night_orders, 0)
            AS cm_per_order

    FROM city_costs AS c

    LEFT JOIN city_orders AS o
        ON c.city_clean = o.city_clean
),

city_ranking AS (

    SELECT
        *,

        RANK() OVER (
            ORDER BY cm_per_order ASC NULLS LAST
        ) AS loss_rank

    FROM city_contribution

    WHERE night_orders > 0
)

SELECT
    city_clean,
    night_orders,
    total_fixed_cost,
    total_contribution,
    cm_per_order,
    loss_rank

FROM city_ranking

WHERE loss_rank = 1

ORDER BY city_clean;
