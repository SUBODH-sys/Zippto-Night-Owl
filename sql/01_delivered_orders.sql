-- Zippto Night Owl | Q01
-- How many delivered orders are there after cleaning (all 16 weeks)?
-- Engine: DuckDB
-- Run 00_setup_views.sql first.

SELECT
    COUNT(*) AS delivered_orders

FROM orders;
