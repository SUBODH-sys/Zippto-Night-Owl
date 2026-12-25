-- Zippto Night Owl
-- DuckDB analytical view registration
-- Execute from the project root before running question SQL.
-- Requires the Day 2 processed analytical datasets.

SET TimeZone = 'Asia/Kolkata';

CREATE OR REPLACE VIEW orders AS
SELECT *
FROM read_parquet('outputs/processed/orders_clean.parquet');

CREATE OR REPLACE VIEW rider_cost AS
SELECT *
FROM read_parquet('outputs/processed/rider_cost_by_hour.parquet');

CREATE OR REPLACE VIEW store_nights AS
SELECT *
FROM read_parquet('outputs/processed/store_night_calendar.parquet');

CREATE OR REPLACE VIEW stores AS
SELECT *
FROM read_parquet('outputs/processed/stores.parquet');

CREATE OR REPLACE VIEW experiment AS
SELECT *
FROM read_parquet('outputs/processed/experiment_assignment.parquet');

CREATE OR REPLACE VIEW customers AS
SELECT *
FROM read_parquet('outputs/processed/customers.parquet');

CREATE OR REPLACE VIEW raw_orders AS
SELECT *
FROM read_csv(
    'Dataset/orders.csv',
    header = true,
    all_varchar = true
);
