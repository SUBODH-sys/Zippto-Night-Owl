-- Zippto Night Owl | Q11
-- How many raw rows have timestamps stamped in UTC?
-- Engine: DuckDB
-- Run 00_setup_views.sql first.

SELECT
    COUNT(*) AS raw_rows,

    COUNT(*) FILTER (
        WHERE RIGHT(created_at, 1) = 'Z'
    ) AS utc_rows,

    COUNT(*) FILTER (
        WHERE RIGHT(created_at, 1) <> 'Z'
    ) AS non_utc_rows,

    100.0 * COUNT(*) FILTER (
        WHERE RIGHT(created_at, 1) = 'Z'
    ) / COUNT(*) AS utc_share_pct

FROM raw_orders;
