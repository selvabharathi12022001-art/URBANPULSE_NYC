
# UrbanPulse NYC – 311 Service Request Analytics

## Project Overview

UrbanPulse NYC is a data analytics project that analyzes
New York City's 311 service requests to understand complaint
patterns, agency workloads, resolution performance and
geographic complaint concentration.

## Developed By

Selvabharathi

GUVI – Artificial Intelligence and Machine Learning

## Technologies Used

- Python
- Pandas
- NumPy
- MySQL
- SQLAlchemy
- Matplotlib
- Seaborn
- Plotly
- Streamlit
- VS Code
- Git and GitHub

## Data Source

NYC Open Data – 311 Service Requests

API:
https://data.cityofnewyork.us/resource/erm2-nwe9.json

## Project Workflow

1. Data Extraction using API
2. Data Cleaning and Validation
3. Feature Engineering
4. Exploratory Data Analysis
5. Statistical Analysis
6. MySQL Database Integration
7. SQL Analyst Investigations
8. Interactive Streamlit Dashboard
9. Documentation

## Dataset Summary

| Metric | Value |
|---|---:|
| Total Records | 100,000 |
| Original Columns | 25 |
| Cleaned Columns | 43 |
| Duplicate IDs | 0 |
| Closed Requests | 99,317 |
| Open Requests | 683 |
| Valid Resolution Records | 99,313 |
| Invalid Resolution Records | 4 |

## Statistical Findings

| Metric | Value |
|---|---:|
| Mean Resolution Hours | 194.02 |
| Median Resolution Hours | 11.19 |
| Standard Deviation | 785.64 |
| Variance | 617232.92 |
| Skewness | 8.14 |
| IQR | 44.23 |
| Outlier Count | 13,761 |
| Outlier Percentage | 13.86% |

## Key Insights

- Residential noise is the leading complaint category
  in the extracted sample.
- NYPD handles the highest request volume.
- The recorded closure rate is approximately 99.32%.
- Resolution time is highly right-skewed.
- Median resolution time is more representative of a
  typical request than the mean.
- Approximately 13.86% of valid resolution records
  are identified as IQR-based outliers.

## SQL Analysis

The project includes 15 SQL analyst investigations
covering complaint categories, agency workloads,
borough distribution, temporal demand, resolution
statistics, outliers and closure rates.

Database: urban_pulse_db

Table: nyc_311_requests

## Streamlit Dashboard Features

- Five Key Performance Indicators
- Interactive Borough Filter
- Agency Filter
- Complaint Type Filter
- Month Filter
- Complaint and Agency Analysis
- Temporal Demand Analysis
- Resolution Performance Analysis
- Geographic Complaint Mapping
- Filtered Data Explorer
- CSV Download

## Project Structure

    URBANPULSE_NYC/
    ├── data/
    ├── outputs/
    ├── data_Extraction.py
    ├── data_cleaning.py
    ├── EDA_analysis.py
    ├── mysql_loader.py
    ├── sql_analysis.sql
    ├── data_dictionary.py
    ├── app.py
    ├── requirements.txt
    ├── .gitignore
    └── README.md

## Installation

Create a virtual environment:

    python -m venv venv

Activate the virtual environment:

    .\venv\Scripts\Activate.ps1

Install dependencies:

    pip install -r requirements.txt

Create a local MySQL database named urban_pulse_db.

Create a local .env file with the following variables:

    DB_HOST=localhost
    DB_PORT=3306
    DB_USER=root
    DB_PASSWORD=your_password
    DB_NAME=urban_pulse_db

Run the project scripts in sequence:

    python data_Extraction.py
    python data_cleaning.py
    python EDA_analysis.py
    python mysql_loader.py
    python data_dictionary.py

Execute sql_analysis.sql using MySQL Workbench.

## Launch Dashboard

    python -m streamlit run app.py

Open the following URL:

http://localhost:8501

## Limitations

The extracted dataset contains 97,890 records from
January 2025 and 2,110 records from October 2025.

Therefore, the findings represent the extracted sample
and should not be interpreted as complete annual trends.

Recorded closure does not necessarily indicate that
the underlying complaint was fully resolved.

## Conclusion

UrbanPulse NYC demonstrates an end-to-end data analytics
workflow using Python, SQL, statistical analysis and
interactive visualization to understand urban service
request patterns and operational performance.
