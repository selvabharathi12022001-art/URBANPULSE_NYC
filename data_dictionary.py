
import pandas as pd
from pathlib import Path

# Load cleaned dataset
df = pd.read_csv(
    "data/nyc_311_cleaned.csv",
    low_memory=False
)

# Column descriptions
descriptions = {
    "unique_key": "Unique service request ID",
    "created_date": "Request creation date and time",
    "closed_date": "Request closure date and time",
    "agency": "Responsible agency code",
    "agency_name": "Full name of responsible agency",
    "complaint_type": "Main complaint category",
    "descriptor": "Detailed complaint description",
    "location_type": "Type of incident location",
    "incident_zip": "Incident ZIP code",
    "incident_address": "Address of the incident",
    "street_name": "Street name",
    "city": "City of the incident",
    "status": "Recorded service request status",
    "due_date": "Expected completion date",
    "resolution_description": "Recorded resolution details",
    "resolution_action_updated_date": "Resolution update timestamp",
    "community_board": "Community board identifier",
    "borough": "NYC borough",
    "x_coordinate_state_plane": "State plane X coordinate",
    "y_coordinate_state_plane": "State plane Y coordinate",
    "open_data_channel_type": "Request submission channel",
    "park_facility_name": "Park facility name",
    "park_borough": "Borough of park facility",
    "latitude": "Geographic latitude",
    "longitude": "Geographic longitude",
    "resolution_hours": "Resolution duration in hours",
    "created_month": "Month of request creation",
    "created_weekday": "Weekday of request creation",
    "created_hour": "Hour of request creation",
    "is_closed": "Recorded closure indicator",
    "usable_coordinates": "Usable geographic coordinate indicator"
}

dictionary = []

for column in df.columns:

    valid_values = df[column].dropna()

    dictionary.append({
        "Column Name": column,
        "Data Type": str(df[column].dtype),
        "Description": descriptions.get(
            column,
            "Review feature definition in cleaning script"
        ),
        "Non Null Count": int(df[column].notna().sum()),
        "Missing Count": int(df[column].isna().sum()),
        "Missing Percentage": round(
            df[column].isna().mean() * 100, 2
        ),
        "Unique Values": df[column].nunique(),
        "Sample Value": (
            str(valid_values.iloc[0])
            if not valid_values.empty else "N/A"
        )
    })

data_dictionary = pd.DataFrame(dictionary)

# Save output
Path("outputs").mkdir(exist_ok=True)

data_dictionary.to_csv(
    "outputs/data_dictionary.csv",
    index=False
)

print("=" * 55)
print("DATA DICTIONARY GENERATED SUCCESSFULLY")
print("=" * 55)
print(f"Total Records: {len(df):,}")
print(f"Total Columns: {len(df.columns)}")
print(f"Documented Columns: {len(data_dictionary)}")

print("\nColumn Names:")
for i, column in enumerate(df.columns, 1):
    print(f"{i}. {column}")

print("\nSaved: outputs/data_dictionary.csv")
print("=" * 55)
