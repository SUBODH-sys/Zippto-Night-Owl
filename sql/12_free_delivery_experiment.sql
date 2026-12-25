-- Zippto Night Owl | Q12
-- Experiment: how many night orders per assigned user did the free-delivery group and the control group place since launch, and what is the % lift?
-- Engine: DuckDB
-- Run 00_setup_views.sql first.

WITH customer_night_orders AS (

    SELECT
        customer_id,

        COUNT(*) AS night_orders

    FROM orders

    WHERE is_post_launch
        AND is_night

    GROUP BY customer_id
),

assigned_population AS (

    SELECT
        e.customer_id,
        e.experiment_group,

        COALESCE(n.night_orders, 0)
            AS night_orders

    FROM experiment AS e

    LEFT JOIN customer_night_orders AS n
        ON e.customer_id = n.customer_id
),

group_metrics AS (

    SELECT
        experiment_group,

        COUNT(*) AS assigned_users,

        COUNT(*) FILTER (
            WHERE night_orders > 0
        ) AS active_night_users,

        COUNT(*) FILTER (
            WHERE night_orders = 0
        ) AS zero_order_users,

        SUM(night_orders) AS total_night_orders,

        AVG(night_orders) AS orders_per_assigned_user,

        100.0 * COUNT(*) FILTER (
            WHERE night_orders > 0
        ) / COUNT(*) AS activation_rate_pct,

        SUM(night_orders) * 1.0
            / NULLIF(
                COUNT(*) FILTER (
                    WHERE night_orders > 0
                ),
                0
            ) AS orders_per_active_user

    FROM assigned_population

    GROUP BY experiment_group
),

control_reference AS (

    SELECT
        orders_per_assigned_user
            AS control_orders_per_user

    FROM group_metrics

    WHERE experiment_group = 'control'
)

SELECT
    g.*,

    g.orders_per_assigned_user
        - c.control_orders_per_user
        AS absolute_lift,

    100.0 * (
        g.orders_per_assigned_user
        / NULLIF(c.control_orders_per_user, 0)
        - 1
    ) AS lift_vs_control_pct

FROM group_metrics AS g

CROSS JOIN control_reference AS c

ORDER BY
    CASE
        WHEN g.experiment_group = 'free_delivery'
            THEN 1
        ELSE 2
    END;
