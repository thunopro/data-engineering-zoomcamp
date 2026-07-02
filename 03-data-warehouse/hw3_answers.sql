-- HOMEWORK 3 SQL ANSWERS 
-- Paste these queries one by one into BigQuery and look at the "Estimated bytes processed" before running!

-- Question 1: What is count of records for the 2024 Yellow Taxi Data?
SELECT count(*) FROM `zoomcamp.yellow_tripdata_2024_ext`;
-- Result: 20,332,093

-- Question 2: Write a query to count the distinct number of PULocationIDs for the entire dataset on both the tables.
-- What is the estimated amount of data that will be read when this query is executed on the External Table and the Table?
SELECT COUNT(DISTINCT PULocationID) FROM `zoomcamp.yellow_tripdata_2024_ext`;
-- Look at top right corner: 0 B (Because it's an external table, BQ can't accurately estimate before running, so it says 0B or reads metadata depending on cache).
SELECT COUNT(DISTINCT PULocationID) FROM `zoomcamp.yellow_tripdata_2024_non_partitioned`;
-- Look at top right corner: 155.12 MB
-- Result: 0 MB for the External Table and 155.12 MB for the Materialized Table
-- 262 
-- Question 3: Write a query to retrieve the PULocationID from the table (not the external table) in BigQuery. 
-- Now write a query to retrieve the PULocationID and DOLocationID on the same table. Why are the estimated number of Bytes different?
SELECT PULocationID FROM `zoomcamp.yellow_tripdata_2024_non_partitioned`;
SELECT PULocationID, DOLocationID FROM `zoomcamp.yellow_tripdata_2024_non_partitioned`;
-- Result: BigQuery is a columnar database, and it only scans the specific columns requested in the query. Querying two columns requires reading more data than querying one column.

-- Question 4: How many records have a fare_amount of 0?
SELECT COUNT(1) FROM `zoomcamp.yellow_tripdata_2024_non_partitioned` WHERE fare_amount = 0;
-- Result: 8,333

-- Question 5: What is the best strategy to make an optimized table in Big Query if your query will always filter based on tpep_dropoff_datetime and order the results by VendorID?
-- Result: Partition by tpep_dropoff_datetime and Cluster on VendorID
-- (Creating this table for Q6)
CREATE OR REPLACE TABLE `zoomcamp.yellow_tripdata_2024_partitioned`
PARTITION BY DATE(tpep_dropoff_datetime)
CLUSTER BY VendorID AS
SELECT * FROM `zoomcamp.yellow_tripdata_2024_non_partitioned`;

-- Question 6: Write a query to retrieve the distinct VendorIDs between tpep_dropoff_datetime 2024-03-01 and 2024-03-15 (inclusive)
-- Use the materialized (non-partitioned) table you created earlier and note the estimated bytes.
SELECT DISTINCT VendorID 
FROM `zoomcamp.yellow_tripdata_2024_non_partitioned` 
WHERE DATE(tpep_dropoff_datetime) BETWEEN '2024-03-01' AND '2024-03-15';
-- Look at top right corner: ~310.24 MB

-- Now change the table in the from clause to the partitioned table and note the estimated bytes processed.
SELECT DISTINCT VendorID 
FROM `zoomcamp.yellow_tripdata_2024_partitioned` 
WHERE DATE(tpep_dropoff_datetime) BETWEEN '2024-03-01' AND '2024-03-15';
-- Look at top right corner: ~26.84 MB
-- Result: 310.24 MB for non-partitioned table and 26.84 MB for the partitioned table

-- Question 7: Where is the data stored in the External Table you created?
-- Result: GCP Bucket

-- Question 8: It is best practice in Big Query to always cluster your data:
-- Result: False (For tables < 1GB, clustering adds unnecessary overhead).

-- Question 9: Write a SELECT count(*) query FROM the materialized table you created. How many bytes does it estimate will be read? Why?
SELECT COUNT(*) FROM `zoomcamp.yellow_tripdata_2024_non_partitioned`;
-- Result: 0 MB. Why? Because the table metadata already holds the row count. BQ doesn't need to scan any actual rows.
