-- Zippto Night Owl | Q06
-- What is the contribution margin per order for night and for day orders since launch (net revenue after discounts, minus rider cost, packaging and night store cost, including store-nights with no orders)?
-- Engine: DuckDB
-- Run 00_setup_views.sql first.

WITH order_financials AS (

    SELECT
        o.is_night,

        COUNT(*) AS total_orders,

        SUM(
            ((o.gmv_paise - o.discount_paise) / 100.0)
            * 0.22
            + o.delivery_fee
        ) AS total_net_revenue,

        SUM(
            r.rider_cost_per_order + 7.0
        ) AS total_variable_cost,

        COUNT(*) FILTER (
            WHERE r.rider_cost_per_order IS NULL
        ) AS missing_rider_costs

    FROM orders AS o

    LEFT JOIN rider_cost AS r
        ON o.order_hour = r.hour

    WHERE o.is_post_launch

    GROUP BY o.is_night
),

calendar_costs AS (

    SELECT
        SUM(night_store_cost) AS night_fixed_cost

    FROM store_nights
),

period_financials AS (

    SELECT
        f.*,

        CASE
            WHEN f.is_night THEN c.night_fixed_cost
            ELSE 0.0
        END AS total_fixed_cost

    FROM order_financials AS f

    CROSS JOIN calendar_costs AS c
)

SELECT
    CASE
        WHEN is_night THEN 'Night'
        ELSE 'Day'
    END AS period,

    total_orders,
    total_net_revenue,
    total_variable_cost,
    total_fixed_cost,
    missing_rider_costs,

    total_net_revenue
        - total_variable_cost
        - total_fixed_cost
        AS total_contribution,

    (
        total_net_revenue
        - total_variable_cost
        - total_fixed_cost
    ) / total_orders AS cm_per_order

FROM period_financials

ORDER BY is_night DESC;
