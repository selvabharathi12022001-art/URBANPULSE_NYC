
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

# Load cleaned dataset
df = pd.read_csv(
    "data/nyc_311_cleaned.csv",
    low_memory=False
)

# Create output folders
Path("outputs/charts").mkdir(
    parents=True, exist_ok=True
)

sns.set_theme(style="whitegrid")

# Valid resolution durations
resolution = df["resolution_hours"].dropna()

if resolution.empty:
    raise ValueError("No valid resolution durations.")

# 1. Descriptive statistics
mean = resolution.mean()
median = resolution.median()
mode = resolution.mode().iloc[0]

minimum = resolution.min()
maximum = resolution.max()

variance = resolution.var()
std_dev = resolution.std()
skewness = resolution.skew()

# 2. Quartiles and IQR
q1 = resolution.quantile(0.25)
q3 = resolution.quantile(0.75)

iqr = q3 - q1

lower_bound = q1 - 1.5 * iqr
upper_bound = q3 + 1.5 * iqr

# 3. Identify outliers
outliers = df[
    (df["resolution_hours"] < lower_bound) |
    (df["resolution_hours"] > upper_bound)
]

outlier_percentage = (
    len(outliers) / len(resolution)
) * 100

# 4. Statistical summary
statistics = {
    "Valid Records": len(resolution),
    "Mean": mean,
    "Median": median,
    "Mode": mode,
    "Minimum": minimum,
    "Maximum": maximum,
    "Range": maximum - minimum,
    "Variance": variance,
    "Standard Deviation": std_dev,
    "Skewness": skewness,
    "Q1": q1,
    "Q3": q3,
    "IQR": iqr,
    "Lower Bound": lower_bound,
    "Upper Bound": upper_bound,
    "Outlier Count": len(outliers),
    "Outlier Percentage": outlier_percentage
}

stats_df = pd.DataFrame(
    statistics.items(),
    columns=["Metric", "Value"]
)

stats_df.to_csv(
    "outputs/statistical_summary.csv",
    index=False
)

print("\nSTATISTICAL SUMMARY")
print("=" * 50)
print(stats_df.to_string(index=False))

# Save outlier records
outliers.to_csv(
    "outputs/resolution_outliers.csv",
    index=False
)

# Function to save charts
def save_chart(filename):
    plt.tight_layout()
    plt.savefig(
        f"outputs/charts/{filename}",
        dpi=150,
        bbox_inches="tight"
    )
    plt.close()

# 5. Resolution time histogram
plt.figure(figsize=(10, 6))

sns.histplot(
    resolution,
    bins=50,
    color="steelblue"
)

plt.title("Resolution Time Distribution")
plt.xlabel("Resolution Hours")
plt.ylabel("Frequency")

save_chart("01_resolution_histogram.png")

# 6. Resolution time boxplot
plt.figure(figsize=(10, 5))

sns.boxplot(
    x=resolution,
    color="skyblue"
)

plt.title("Resolution Time Outlier Analysis")
plt.xlabel("Resolution Hours")

save_chart("02_resolution_boxplot.png")

# 7. Top 10 complaint categories
top_complaints = (
    df["complaint_type"]
    .value_counts()
    .head(10)
)

plt.figure(figsize=(12, 6))

top_complaints.sort_values().plot(
    kind="barh",
    color="teal"
)

plt.title("Top 10 Complaint Categories")
plt.xlabel("Number of Requests")
plt.ylabel("Complaint Type")

save_chart("03_top_complaints.png")

# 8. Complaints by borough
borough_counts = (
    df["borough"]
    .fillna("MISSING")
    .value_counts()
)

plt.figure(figsize=(10, 6))

borough_counts.plot(
    kind="bar",
    color="royalblue"
)

plt.title("Requests by Borough")
plt.xlabel("Borough")
plt.ylabel("Number of Requests")
plt.xticks(rotation=30)

save_chart("04_borough_analysis.png")

# 9. Agency workload
agency_counts = (
    df["agency"]
    .value_counts()
    .head(10)
)

plt.figure(figsize=(10, 6))

agency_counts.sort_values().plot(
    kind="barh",
    color="coral"
)

plt.title("Top 10 Agencies by Workload")
plt.xlabel("Number of Requests")

save_chart("05_agency_workload.png")

# 10. Monthly complaint trend
monthly = (
    df.groupby("created_month")
    .size()
    .sort_index()
)

plt.figure(figsize=(12, 6))

monthly.plot(
    kind="line",
    marker="o",
    color="darkblue"
)

plt.title("Monthly Request Trend")
plt.xlabel("Month")
plt.ylabel("Number of Requests")
plt.xticks(rotation=45)

save_chart("06_monthly_trend.png")

# 11. Hourly demand
hourly = (
    df.groupby("created_hour")
    .size()
    .reindex(range(24), fill_value=0)
)

plt.figure(figsize=(12, 6))

hourly.plot(
    kind="bar",
    color="mediumpurple"
)

plt.title("Complaint Demand by Hour")
plt.xlabel("Hour of Day")
plt.ylabel("Number of Requests")

save_chart("07_hourly_demand.png")

# 12. Weekday analysis
weekdays = [
    "Monday", "Tuesday", "Wednesday",
    "Thursday", "Friday",
    "Saturday", "Sunday"
]

weekday_counts = (
    df["created_weekday"]
    .value_counts()
    .reindex(weekdays, fill_value=0)
)

plt.figure(figsize=(10, 6))

weekday_counts.plot(
    kind="bar",
    color="seagreen"
)

plt.title("Complaint Demand by Weekday")
plt.xlabel("Weekday")
plt.ylabel("Number of Requests")
plt.xticks(rotation=30)

save_chart("08_weekday_analysis.png")

# 13. Recorded closure analysis
closure_counts = (
    df["is_closed"]
    .value_counts()
    .reindex([1, 0], fill_value=0)
)

plt.figure(figsize=(7, 7))

plt.pie(
    closure_counts,
    labels=["Closed", "Open"],
    autopct="%1.2f%%",
    colors=["seagreen", "orange"],
    startangle=90
)

plt.title("Recorded Closure Distribution")

save_chart("09_closure_analysis.png")

# 14. Missing values analysis
missing = (
    df.isnull().mean() * 100
).sort_values(ascending=False)

missing = missing[missing > 0]

plt.figure(figsize=(12, 8))

if not missing.empty:
    missing.sort_values().plot(
        kind="barh",
        color="salmon"
    )
else:
    plt.text(0.5, 0.5, "No missing values",
             ha="center")

plt.title("Missing Values by Column")
plt.xlabel("Missing Percentage")

save_chart("10_missing_values.png")

# Final summary
print("\n" + "=" * 50)
print("EDA COMPLETED SUCCESSFULLY")
print("=" * 50)

print("Total Records:", len(df))
print("Valid Resolution Records:", len(resolution))
print("Mean Resolution Hours:", round(mean, 2))
print("Median Resolution Hours:", round(median, 2))
print("Skewness:", round(skewness, 2))
print("IQR:", round(iqr, 2))
print("Total Outliers:", len(outliers))
print("Outlier Percentage:", round(outlier_percentage, 2))

print("\n10 Charts Generated Successfully!")
print("Statistical Summary Saved!")
print("Outlier Records Saved!")
print("=" * 50)
