
import pandas as pd
import numpy as np
import json
from pathlib import Path

# 1. Load raw dataset
df = pd.read_csv(
    "data/nyc_311_raw.csv",
    dtype=str,
    low_memory=False
)

raw_count = len(df)

print("Original shape:", df.shape)

# 2. Inspect dataset
print("\nDataset information:")
df.info()

print("\nMissing values before cleaning:")
print(df.isnull().sum())

# 3. Remove unwanted whitespace
for col in df.columns:
    df[col] = df[col].str.strip()
    df[col] = df[col].replace("", np.nan)

# 4. Remove missing request IDs
missing_ids = int(df["unique_key"].isna().sum())

df = df.dropna(subset=["unique_key"])

# 5. Remove duplicate records
duplicate_count = int(
    df.duplicated(subset=["unique_key"]).sum()
)

df = df.drop_duplicates(
    subset=["unique_key"],
    keep="first"
).copy()

print("\nMissing IDs removed:", missing_ids)
print("Duplicate IDs removed:", duplicate_count)

# 6. Convert date columns
date_columns = [
    "created_date",
    "closed_date",
    "due_date",
    "resolution_action_updated_date"
]

for col in date_columns:
    if col in df.columns:

        original = df[col].copy()

        df[col] = pd.to_datetime(
            df[col],
            errors="coerce",
            format="mixed"
        )

        df[f"invalid_{col}"] = (
            original.notna() & df[col].isna()
        )

# 7. Convert numerical columns
numeric_columns = [
    "latitude",
    "longitude",
    "x_coordinate_state_plane",
    "y_coordinate_state_plane"
]

for col in numeric_columns:
    if col in df.columns:

        original = df[col].copy()

        df[col] = pd.to_numeric(
            df[col],
            errors="coerce"
        )

        df[f"invalid_{col}"] = (
            original.notna() & df[col].isna()
        )

# 8. Standardize categorical columns
for col in ["borough", "agency", "status"]:
    if col in df.columns:
        df[col] = df[col].str.upper()

# 9. Validate geographical coordinates
df["invalid_coordinates"] = (
    (df["latitude"].notna() &
     ~df["latitude"].between(-90, 90))
    |
    (df["longitude"].notna() &
     ~df["longitude"].between(-180, 180))
)

df["usable_coordinates"] = (
    df["latitude"].notna()
    & df["longitude"].notna()
    & ~df["invalid_coordinates"]
)

# 10. Create closure indicator
df["is_closed"] = (
    df["closed_date"].notna().astype(int)
)

# 11. Calculate resolution time in hours
df["resolution_hours"] = (
    df["closed_date"] - df["created_date"]
).dt.total_seconds() / 3600

# Identify negative resolution durations
df["invalid_resolution"] = (
    df["resolution_hours"] < 0
)

# Replace invalid durations with null
df.loc[
    df["invalid_resolution"],
    "resolution_hours"
] = np.nan

# 12. Feature engineering
df["created_year"] = (
    df["created_date"].dt.year
)

df["created_month"] = (
    df["created_date"].dt.strftime("%Y-%m")
)

df["created_weekday"] = (
    df["created_date"].dt.day_name()
)

df["created_hour"] = (
    df["created_date"].dt.hour
)

# 13. Identify resolution over 72 hours
df["over_72_hours"] = np.where(
    df["resolution_hours"].notna(),
    (df["resolution_hours"] > 72).astype(int),
    np.nan
)

# 14. Validate cleaned dataset
assert df["unique_key"].is_unique

assert df["resolution_hours"].dropna().ge(0).all()

assert raw_count == (
    len(df) + missing_ids + duplicate_count
)

# 15. Save cleaned dataset
Path("data").mkdir(exist_ok=True)

df.to_csv(
    "data/nyc_311_cleaned.csv",
    index=False
)

# 16. Generate data quality report
quality = pd.DataFrame({
    "column_name": df.columns,
    "data_type": df.dtypes.astype(str).values,
    "missing_count": df.isnull().sum().values,
    "missing_percentage":
        (df.isnull().mean() * 100).round(2).values
})

quality.to_csv(
    "data/data_quality_report.csv",
    index=False
)

# 17. Generate validation log
validation = {
    "raw_records": raw_count,
    "cleaned_records": len(df),
    "missing_ids_removed": missing_ids,
    "duplicate_ids_removed": duplicate_count,
    "invalid_resolution_count":
        int(df["invalid_resolution"].sum()),
    "invalid_coordinates_count":
        int(df["invalid_coordinates"].sum()),
    "recorded_closed_requests":
        int(df["is_closed"].sum()),
    "open_requests":
        int((df["is_closed"] == 0).sum()),
    "valid_resolution_records":
        int(df["resolution_hours"].notna().sum()),
    "created_date_min":
        str(df["created_date"].min()),
    "created_date_max":
        str(df["created_date"].max())
}

with open("data/validation_log.json", "w") as file:
    json.dump(validation, file, indent=4)

# 18. Display final summary
print("\n" + "=" * 50)
print("DATA CLEANING COMPLETED SUCCESSFULLY")
print("=" * 50)

print("Raw records:", raw_count)
print("Cleaned records:", len(df))
print("Missing IDs removed:", missing_ids)
print("Duplicate IDs removed:", duplicate_count)
print("Invalid resolution:", df["invalid_resolution"].sum())
print("Closed requests:", df["is_closed"].sum())
print("Open requests:", (df["is_closed"] == 0).sum())
print("Final dataset shape:", df.shape)

print("\nCleaned CSV saved successfully!")
print("Data quality report generated!")
print("Validation log generated!")

print("=" * 50)
