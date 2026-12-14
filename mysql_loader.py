
import pandas as pd
import os
import json
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL
from sqlalchemy.types import (
    VARCHAR, TEXT, DATETIME,
    FLOAT, Integer, Boolean
)

# Load database credentials
load_dotenv()

# Database connection
connection_url = URL.create(
    drivername="mysql+mysqlconnector",
    username=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST"),
    port=int(os.getenv("DB_PORT", "3306")),
    database=os.getenv("DB_NAME"),
    query={"charset": "utf8mb4"}
)

engine = create_engine(
    connection_url,
    pool_pre_ping=True
)

# Test database connection
with engine.connect() as conn:
    version = conn.execute(
        text("SELECT VERSION()")
    ).scalar()

    print("MySQL connection successful!")
    print("MySQL Version:", version)

# Load cleaned dataset
df = pd.read_csv(
    "data/nyc_311_cleaned.csv",
    dtype={
        "unique_key": str,
        "incident_zip": str
    },
    low_memory=False
)

print("CSV Records:", len(df))
print("CSV Columns:", len(df.columns))

assert len(df) == 100000
assert df["unique_key"].is_unique
assert df["unique_key"].notna().all()

# Convert date columns
date_columns = [
    "created_date",
    "closed_date",
    "due_date",
    "resolution_action_updated_date"
]

for col in date_columns:
    df[col] = pd.to_datetime(
        df[col],
        errors="coerce",
        format="mixed"
    )

# Define MySQL data types
sql_types = {}

for col in df.columns:

    if col in date_columns:
        sql_types[col] = DATETIME()

    elif col == "unique_key":
        sql_types[col] = VARCHAR(30)

    elif col == "incident_zip":
        sql_types[col] = VARCHAR(20)

    elif col in [
        "created_year",
        "created_hour",
        "is_closed",
        "over_72_hours"
    ]:
        sql_types[col] = Integer()

    elif pd.api.types.is_bool_dtype(df[col]):
        sql_types[col] = Boolean()

    elif pd.api.types.is_numeric_dtype(df[col]):
        sql_types[col] = FLOAT(precision=53)

    else:
        sql_types[col] = TEXT()

# Use staging table for safe loading
staging_table = "nyc_311_requests_staging"
final_table = "nyc_311_requests"

# Prevent accidental overwrite
with engine.connect() as conn:
    exists = conn.execute(text("""
        SELECT COUNT(*)
        FROM information_schema.tables
        WHERE table_schema = DATABASE()
        AND table_name = 'nyc_311_requests'
    """)).scalar()

    if exists:
        raise SystemExit(
            "Final table already exists. "
            "Stopping to prevent overwrite."
        )

# Load data in batches
BATCH_SIZE = 5000

print("\nStarting MySQL data loading...")

for start in range(0, len(df), BATCH_SIZE):

    batch = df.iloc[start:start + BATCH_SIZE]

    batch.to_sql(
        name=staging_table,
        con=engine,
        if_exists="replace" if start == 0 else "append",
        index=False,
        dtype=sql_types,
        chunksize=1000
    )

    print(
        f"Loaded: {min(start + BATCH_SIZE, len(df)):,}"
        f" / {len(df):,} records"
    )

# Validate database records
with engine.begin() as conn:

    total = conn.execute(text("""
        SELECT COUNT(*)
        FROM nyc_311_requests_staging
    """)).scalar()

    unique_ids = conn.execute(text("""
        SELECT COUNT(DISTINCT unique_key)
        FROM nyc_311_requests_staging
    """)).scalar()

    columns = conn.execute(text("""
        SELECT COUNT(*)
        FROM information_schema.columns
        WHERE table_schema = DATABASE()
        AND table_name = 'nyc_311_requests_staging'
    """)).scalar()

    assert total == len(df)
    assert unique_ids == len(df)
    assert columns == len(df.columns)

    # Add primary key
    conn.execute(text("""
        ALTER TABLE nyc_311_requests_staging
        ADD PRIMARY KEY (unique_key)
    """))

    # Add index for date analysis
    conn.execute(text("""
        CREATE INDEX idx_created_date
        ON nyc_311_requests_staging (created_date)
    """))

    # Rename validated table
    conn.execute(text("""
        RENAME TABLE nyc_311_requests_staging
        TO nyc_311_requests
    """))

# Save database validation report
validation = {
    "database": os.getenv("DB_NAME"),
    "table": final_table,
    "csv_records": len(df),
    "mysql_records": int(total),
    "unique_ids": int(unique_ids),
    "duplicate_ids": int(total - unique_ids),
    "total_columns": int(columns),
    "validation_status": "SUCCESS"
}

with open(
    "data/mysql_validation_log.json",
    "w"
) as file:
    json.dump(validation, file, indent=4)

print("\n" + "=" * 50)
print("MYSQL DATA LOADING COMPLETED")
print("=" * 50)

print("Database:", os.getenv("DB_NAME"))
print("Table:", final_table)
print("Total Records:", total)
print("Unique IDs:", unique_ids)
print("Duplicate IDs:", total - unique_ids)
print("Total Columns:", columns)
print("Validation: SUCCESS")

engine.dispose()
