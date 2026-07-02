-- SETUP SCRIPT FOR BIGQUERY HOMEWORK 3
-- Replace 'zoomcamp' with your actual Dataset ID if different.
-- Replace 'zoomcamp-data-2026v3-bucket' with your actual Bucket Name if different.

-- 1. Create an external table using the Yellow Taxi Trip Records (Parquet files)
CREATE OR REPLACE EXTERNAL TABLE `zoomcamp.yellow_tripdata_2024_ext`
OPTIONS (
  format = 'PARQUET',
  uris = ['gs://zoomcamp-data-2026v3-bucket/yellow_taxi_2024/yellow_tripdata_2024-*.parquet']
);

-- 2. Create a (regular/materialized) table in BQ using the External Table
-- (do not partition or cluster this table as instructed by the homework)
CREATE OR REPLACE TABLE `zoomcamp.yellow_tripdata_2024_non_partitioned` AS
SELECT * FROM `zoomcamp.yellow_tripdata_2024_ext`;
