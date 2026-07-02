import os
import requests
import pandas as pd
from google.cloud import storage
from google.cloud import bigquery

# --- CONFIGURATION ---
CREDENTIALS_FILE = "/home/luongminhthu/Documents/imp/zoomcamp-data-2026v3-0c322a7f2625.json"
BUCKET_NAME = "zoomcamp-data-2026v3-bucket"
PROJECT_ID = "zoomcamp-data-2026v3"
DATASET_NAME = "nytaxi"

os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = CREDENTIALS_FILE

init_url = "https://github.com/DataTalksClub/nyc-tlc-data/releases/download/"

def upload_to_gcs(bucket_name, object_name, local_file):
    client = storage.Client()
    bucket = client.bucket(bucket_name)
    blob = bucket.blob(object_name)
    blob.upload_from_filename(local_file)

def web_to_gcs(year, service):
    for i in range(12):
        month = f"{i+1:02d}"
        file_name = f"{service}_tripdata_{year}-{month}.csv.gz"
        request_url = f"{init_url}{service}/{file_name}"
        
        print(f"Downloading {request_url} ...")
        try:
            r = requests.get(request_url, timeout=60)
            r.raise_for_status()
            with open(file_name, "wb") as f:
                f.write(r.content)
            
            print(f"Converting {file_name} to Parquet...")
            
            dtypes = {
                "VendorID": "Int64",
                "RatecodeID": "Int64",
                "PULocationID": "Int64",
                "DOLocationID": "Int64",
                "passenger_count": "Int64",
                "payment_type": "Int64",
                "trip_type": "Int64",
                "store_and_fwd_flag": "string",
                "trip_distance": "float64",
                "fare_amount": "float64",
                "extra": "float64",
                "mta_tax": "float64",
                "tip_amount": "float64",
                "tolls_amount": "float64",
                "ehailfee": "float64",
                "improvement_surcharge": "float64",
                "total_amount": "float64",
                "congestion_surcharge": "float64",
            }
            
            if service == "yellow":
                parse_dates = ["tpep_pickup_datetime", "tpep_dropoff_datetime"]
            else:
                parse_dates = ["lpep_pickup_datetime", "lpep_dropoff_datetime"]
                
            df = pd.read_csv(file_name, dtype=dtypes, parse_dates=parse_dates, compression="gzip", low_memory=False)
            
            parquet_file = file_name.replace(".csv.gz", ".parquet")
            df.to_parquet(parquet_file, engine="pyarrow")
            
            print(f"Uploading {parquet_file} to GCS...")
            gcs_path = f"{service}/{parquet_file}"
            upload_to_gcs(BUCKET_NAME, gcs_path, parquet_file)
            
            os.remove(file_name)
            os.remove(parquet_file)
            print(f"✅ Finished {service} {year}-{month}")
        except Exception as e:
            print(f"❌ Failed processing {file_name}: {e}")

def create_bigquery_tables():
    print("Setting up BigQuery dataset and tables...")
    client = bigquery.Client()
    
    # Create dataset if it doesn't exist
    dataset_id = f"{PROJECT_ID}.{DATASET_NAME}"
    dataset = bigquery.Dataset(dataset_id)
    dataset.location = "US"
    try:
        dataset = client.create_dataset(dataset, exists_ok=True)
        print(f"✅ Dataset {dataset_id} is ready.")
    except Exception as e:
        print(f"Error creating dataset: {e}")
        
    # Create yellow_tripdata external table
    query_yellow = f"""
    CREATE OR REPLACE EXTERNAL TABLE `{PROJECT_ID}.{DATASET_NAME}.yellow_tripdata`
    OPTIONS (
      format = 'PARQUET',
      uris = ['gs://{BUCKET_NAME}/yellow/yellow_tripdata_*.parquet']
    );
    """
    try:
        client.query(query_yellow).result()
        print("✅ Created yellow_tripdata external table.")
    except Exception as e:
        print(f"Error creating yellow table: {e}")

    # Create green_tripdata external table
    query_green = f"""
    CREATE OR REPLACE EXTERNAL TABLE `{PROJECT_ID}.{DATASET_NAME}.green_tripdata`
    OPTIONS (
      format = 'PARQUET',
      uris = ['gs://{BUCKET_NAME}/green/green_tripdata_*.parquet']
    );
    """
    try:
        client.query(query_green).result()
        print("✅ Created green_tripdata external table.")
    except Exception as e:
        print(f"Error creating green table: {e}")

if __name__ == "__main__":
    print("🚀 Starting data upload process...")
    web_to_gcs("2019", "green")
    web_to_gcs("2020", "green")
    web_to_gcs("2019", "yellow")
    web_to_gcs("2020", "yellow")
    
    create_bigquery_tables()
    print("🎉 All tasks completed!")
