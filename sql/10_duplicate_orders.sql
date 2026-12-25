-- Zippto Night Owl | Q10
-- How many duplicate order rows did you remove?
-- Engine: DuckDB
-- Run 00_setup_views.sql first.

SELECT
    COUNT(*) AS raw_rows,

    COUNT(DISTINCT order_id)
        AS unique_order_ids,

    COUNT(*) - COUNT(DISTINCT order_id)
        AS duplicate_rows_removed,

    100.0 * (
        COUNT(*) - COUNT(DISTINCT order_id)
    ) / COUNT(*) AS duplicate_rate_pct

FROM raw_orders;
