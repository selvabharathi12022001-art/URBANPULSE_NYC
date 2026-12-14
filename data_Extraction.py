
import requests
import pandas as pd
import time
import json
from pathlib import Path
from datetime import datetime, timezone

# API configuration
URL = "https://data.cityofnewyork.us/resource/erm2-nwe9.json"

TOTAL_RECORDS = 100000
BATCH_SIZE = 1000
MAX_RETRIES = 5

# Create data folder
Path("data").mkdir(exist_ok=True)

# Separate checkpoint file
FILE_PATH = Path("data/nyc_311_checkpoint.csv")
FINAL_PATH = Path("data/nyc_311_raw.csv")

# Selected 25 columns
fields = [
    "unique_key",
    "created_date",
    "closed_date",
    "agency",
    "agency_name",
    "complaint_type",
    "descriptor",
    "location_type",
    "incident_zip",
    "incident_address",
    "street_name",
    "city",
    "status",
    "due_date",
    "resolution_description",
    "resolution_action_updated_date",
    "community_board",
    "borough",
    "x_coordinate_state_plane",
    "y_coordinate_state_plane",
    "open_data_channel_type",
    "park_facility_name",
    "park_borough",
    "latitude",
    "longitude"
]

date_filter = (
    "created_date >= '2025-01-01T00:00:00' "
    "AND created_date < '2026-01-01T00:00:00'"
)

started_at = datetime.now(timezone.utc).isoformat()

# Resume previous download
if FILE_PATH.exists():

    existing = pd.read_csv(
        FILE_PATH,
        dtype=str,
        low_memory=False
    )

    existing = existing.drop_duplicates(
        subset=["unique_key"]
    )

    downloaded = len(existing)
    last_key = int(existing["unique_key"].iloc[-1])

    print(f"Resuming from {downloaded:,} records")

else:
    downloaded = 0
    last_key = None

    print("Starting new extraction...")

session = requests.Session()

# Download records
while downloaded < TOTAL_RECORDS:

    limit = min(
        BATCH_SIZE,
        TOTAL_RECORDS - downloaded
    )

    where = date_filter

    if last_key is not None:
        where += f" AND unique_key > '{last_key}'"

    params = {
        "$select": ",".join(fields),
        "$limit": limit,
        "$order": "unique_key ASC",
        "$where": where
    }

    records = None

    # Retry failed requests
    for attempt in range(1, MAX_RETRIES + 1):

        try:
            print(
                f"Fetching next batch | "
                f"Attempt {attempt}/{MAX_RETRIES}",
                flush=True
            )

            response = session.get(
                URL,
                params=params,
                timeout=(30, 180)
            )

            response.raise_for_status()

            records = response.json()

            break

        except requests.exceptions.RequestException as error:

            print(f"API Error: {error}")

            if attempt == MAX_RETRIES:

                print("\nMaximum retries reached.")
                print("Downloaded batches are preserved.")
                print("Run the same script again to resume.")

                raise SystemExit(1)

            wait_time = attempt * 5

            print(f"Retrying in {wait_time} seconds...")

            time.sleep(wait_time)

    if not records:
        print("No more records available.")
        break

    # Convert batch into DataFrame
    batch_df = pd.DataFrame(
        records,
        columns=fields
    )

    # Save every successful batch
    batch_df.to_csv(
        FILE_PATH,
        mode="a",
        header=not FILE_PATH.exists(),
        index=False
    )

    downloaded += len(batch_df)

    last_key = int(batch_df["unique_key"].iloc[-1])

    print(f"Downloaded: {downloaded:,} records", flush=True)

    time.sleep(1)

# Final dataset validation
if not FILE_PATH.exists():
    raise SystemExit("No records downloaded.")

df = pd.read_csv(
    FILE_PATH,
    dtype=str,
    low_memory=False
)

duplicate_count = int(
    df["unique_key"].duplicated().sum()
)

# Preserve raw extract
df.to_csv(FINAL_PATH, index=False)

# Extraction log
log = {
    "api_url": URL,
    "run_started_utc": started_at,
    "run_completed_utc":
        datetime.now(timezone.utc).isoformat(),
    "target_records": TOTAL_RECORDS,
    "actual_records": len(df),
    "selected_fields": fields,
    "batch_size": BATCH_SIZE,
    "date_filter": date_filter,
    "pagination": "Keyset pagination",
    "duplicate_ids": duplicate_count,
    "target_reached": len(df) >= TOTAL_RECORDS
}

with open("data/extraction_log.json", "w") as file:
    json.dump(log, file, indent=4)

print("\nExtraction finished!")
print("Total records:", len(df))
print("Total columns:", len(df.columns))
print("Duplicate IDs:", duplicate_count)
print("Target reached:", len(df) >= TOTAL_RECORDS)
print("Raw CSV saved successfully!")
