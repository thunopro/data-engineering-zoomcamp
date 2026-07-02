"""@bruin
name: ingestion.trips
type: python
image: python:3.11

connection: duckdb-default

materialization:
  type: table
  strategy: append

columns:
  - name: pickup_datetime
    type: timestamp
    description: "When the meter was engaged"
  - name: dropoff_datetime
    type: timestamp
    description: "When the meter was disengaged"
@bruin"""

import os
import json
import pandas as pd
import requests
from datetime import datetime
from dateutil.relativedelta import relativedelta

def materialize():
    start_date_str = os.environ.get("BRUIN_START_DATE")
    end_date_str = os.environ.get("BRUIN_END_DATE")
    taxi_types = json.loads(os.environ.get("BRUIN_VARS", "{}")).get("taxi_types", ["yellow"])

    if not start_date_str or not end_date_str:
        print("Using default dates as environment variables were not found.")
        start_date_str = "2022-01-01"
        end_date_str = "2022-02-01"

    start_date = datetime.strptime(start_date_str, "%Y-%m-%d")
    end_date = datetime.strptime(end_date_str, "%Y-%m-%d")

    dataframes = []
    current_date = start_date
    while current_date < end_date:
        year = current_date.strftime("%Y")
        month = current_date.strftime("%m")
        
        for taxi_type in taxi_types:
            url = f"https://d37ci6vzurychx.cloudfront.net/trip-data/{taxi_type}_tripdata_{year}-{month}.parquet"
            print(f"Fetching {taxi_type} data from {url}")
            try:
                df = pd.read_parquet(url)
                df.columns = [c.lower() for c in df.columns]
                
                pickup_col = f"tpep_pickup_datetime" if taxi_type == "yellow" else f"lpep_pickup_datetime"
                dropoff_col = f"tpep_dropoff_datetime" if taxi_type == "yellow" else f"lpep_dropoff_datetime"
                
                if pickup_col in df.columns:
                    df = df.rename(columns={pickup_col: "pickup_datetime", dropoff_col: "dropoff_datetime"})
                
                cols_to_keep = ["pickup_datetime", "dropoff_datetime", "pulocationid", "dolocationid", "fare_amount", "payment_type"]
                df = df[cols_to_keep].copy()
                df = df.rename(columns={"pulocationid": "pickup_location_id", "dolocationid": "dropoff_location_id"})
                df["taxi_type"] = taxi_type
                
                dataframes.append(df)
            except Exception as e:
                print(f"Failed to fetch {url}: {e}")
        
        current_date += relativedelta(months=1)

    if not dataframes:
        return pd.DataFrame()
    return pd.concat(dataframes, ignore_index=True)
