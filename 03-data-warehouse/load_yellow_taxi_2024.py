import os
import urllib.request
from google.cloud import storage

# --- CONFIGURATION ---
# Change this to the exact path of your JSON key file (e.g., "/home/luongminhthu/Downloads/my-key.json")
CREDENTIALS_FILE = "/home/luongminhthu/Documents/imp/zoomcamp-data-2026v3-0c322a7f2625.json"

# Replace this with your actual bucket name
BUCKET_NAME = "zoomcamp-data-2026v3-bucket"
# ---------------------

# Authenticate with Google Cloud using the service account key
if CREDENTIALS_FILE != "REPLACE_WITH_YOUR_JSON_KEY_PATH":
    os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = CREDENTIALS_FILE

def download_and_upload():
    if CREDENTIALS_FILE == "REPLACE_WITH_YOUR_JSON_KEY_PATH":
        print("❌ ERROR: Please update the CREDENTIALS_FILE variable with the path to your JSON key.")
        return

    client = storage.Client()
    bucket = client.bucket(BUCKET_NAME)

    base_url = "https://d37ci6vzurychx.cloudfront.net/trip-data"
    
    # Months 1 to 6
    for i in range(1, 7):
        month = f"{i:02d}"
        file_name = f"yellow_tripdata_2024-{month}.parquet"
        file_url = f"{base_url}/{file_name}"
        
        print(f"Downloading {file_name} from internet...")
        # Download locally
        urllib.request.urlretrieve(file_url, file_name)
        
        print(f"Uploading {file_name} to GCS bucket {BUCKET_NAME}...")
        # Upload to GCS
        blob = bucket.blob(f"yellow_taxi_2024/{file_name}")
        blob.upload_from_filename(file_name)
        
        print(f"✅ Successfully uploaded {file_name}")
        
        # Clean up local file to save space
        os.remove(file_name)

if __name__ == "__main__":
    download_and_upload()
    print("🎉 All 6 files have been uploaded to GCS!")
