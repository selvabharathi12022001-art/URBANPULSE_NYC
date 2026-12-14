
import streamlit as st
import pandas as pd
import plotly.express as px
import os

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.engine import URL

# Page configuration
st.set_page_config(
    page_title="UrbanPulse NYC",
    page_icon="🏙️",
    layout="wide"
)

# Database credentials
load_dotenv()

# Load data from MySQL
@st.cache_data(ttl=600)
def load_data():

    url = URL.create(
        drivername="mysql+mysqlconnector",
        username=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT", "3306")),
        database=os.getenv("DB_NAME")
    )

    engine = create_engine(url)

    try:
        df = pd.read_sql(
            "SELECT * FROM nyc_311_requests",
            engine
        )
    finally:
        engine.dispose()

    return df


st.title("🏙️ UrbanPulse NYC")
st.subheader("NYC 311 Service Request Analytics")

st.caption(
    "GUVI AIML Project | Python | SQL | EDA | Streamlit"
)

try:
    df = load_data()
except Exception as e:
    st.error(f"Database connection failed: {e}")
    st.stop()

# Sidebar filters
st.sidebar.header("Dashboard Filters")

filtered = df.copy()

for column, label in [
    ("borough", "Borough"),
    ("agency", "Agency"),
    ("complaint_type", "Complaint Type"),
    ("created_month", "Month")
]:

    options = sorted(
        df[column].dropna().unique().tolist()
    )

    selected = st.sidebar.multiselect(
        label,
        options,
        key=column
    )

    if selected:
        filtered = filtered[
            filtered[column].isin(selected)
        ]

st.sidebar.info(
    f"Showing {len(filtered):,} of {len(df):,} records"
)

st.info(
    "This extracted sample contains records mainly "
    "from January 2025 and October 2025. "
    "It does not represent complete annual demand."
)

if filtered.empty:
    st.warning("No records match the selected filters.")
    st.stop()

# KPI calculations
total = len(filtered)

closed = int(filtered["is_closed"].sum())

opened = total - closed

mean_hours = filtered["resolution_hours"].mean()

median_hours = filtered["resolution_hours"].median()

closure_rate = closed / total * 100

def format_hours(value):
    if pd.isna(value):
        return "N/A"
    return f"{value:,.2f} hrs"

# Five KPI cards
st.header("Key Performance Indicators")

k1, k2, k3, k4, k5 = st.columns(5)

k1.metric("Total Requests", f"{total:,}")

k2.metric("Closed Requests", f"{closed:,}")

k3.metric("Open Requests", f"{opened:,}")

k4.metric(
    "Mean Resolution",
    format_hours(mean_hours)
)

k5.metric(
    "Median Resolution",
    format_hours(median_hours)
)

st.divider()

# Dashboard tabs
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "Complaint Analysis",
    "Time Trends",
    "Resolution Analysis",
    "Geographic Analysis",
    "Data Explorer"
])

# TAB 1: Complaint analysis
with tab1:

    st.header("Complaint and Agency Analysis")

    c1, c2 = st.columns(2)

    with c1:

        complaints = (
            filtered["complaint_type"]
            .value_counts()
            .head(10)
            .rename_axis("Complaint")
            .reset_index(name="Requests")
        )

        fig = px.bar(
            complaints,
            x="Requests",
            y="Complaint",
            orientation="h",
            title="Top 10 Complaint Categories",
            color="Requests"
        )

        fig.update_yaxes(
            autorange="reversed"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    with c2:

        agencies = (
            filtered["agency"]
            .value_counts()
            .rename_axis("Agency")
            .reset_index(name="Requests")
        )

        fig = px.bar(
            agencies,
            x="Agency",
            y="Requests",
            title="Agency Workload",
            color="Requests"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    boroughs = (
        filtered["borough"]
        .fillna("MISSING")
        .value_counts()
        .rename_axis("Borough")
        .reset_index(name="Requests")
    )

    fig = px.bar(
        boroughs,
        x="Borough",
        y="Requests",
        color="Borough",
        title="Requests by Borough"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

# TAB 2: Time trends
with tab2:

    st.header("Temporal Demand Analysis")

    monthly = (
        filtered.groupby("created_month")
        .size()
        .reset_index(name="Requests")
        .sort_values("created_month")
    )

    fig = px.bar(
        monthly,
        x="created_month",
        y="Requests",
        title="Monthly Request Volume in Sample",
        labels={"created_month": "Month"}
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    hourly = (
        filtered.groupby("created_hour")
        .size()
        .reindex(range(24), fill_value=0)
        .rename_axis("Hour")
        .reset_index(name="Requests")
    )

    fig = px.bar(
        hourly,
        x="Hour",
        y="Requests",
        title="Hourly Complaint Demand"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    weekdays = [
        "Monday", "Tuesday", "Wednesday",
        "Thursday", "Friday",
        "Saturday", "Sunday"
    ]

    heatmap = pd.crosstab(
        filtered["created_weekday"],
        filtered["created_hour"]
    ).reindex(
        index=weekdays,
        columns=range(24),
        fill_value=0
    )

    fig = px.imshow(
        heatmap,
        aspect="auto",
        labels={
            "x": "Hour",
            "y": "Weekday",
            "color": "Requests"
        },
        title="Weekday and Hour Demand Heatmap"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

# TAB 3: Resolution analysis
with tab3:

    st.header("Resolution Performance")

    st.metric(
        "Recorded Closure Rate",
        f"{closure_rate:.2f}%"
    )

    c1, c2 = st.columns(2)

    with c1:

        closure = pd.DataFrame({
            "Status": ["Closed", "Open"],
            "Requests": [closed, opened]
        })

        fig = px.pie(
            closure,
            names="Status",
            values="Requests",
            hole=0.4,
            title="Recorded Closure Distribution"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    with c2:

        agency_resolution = (
            filtered.groupby("agency")[
                "resolution_hours"
            ]
            .median()
            .dropna()
            .reset_index()
            .sort_values(
                "resolution_hours",
                ascending=False
            )
        )

        fig = px.bar(
            agency_resolution,
            x="agency",
            y="resolution_hours",
            title="Median Resolution by Agency",
            labels={
                "agency": "Agency",
                "resolution_hours": "Hours"
            }
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    resolution = filtered[
        "resolution_hours"
    ].dropna()

    if not resolution.empty:

        fig = px.histogram(
            resolution,
            nbins=50,
            title="Resolution Time Distribution",
            labels={"value": "Resolution Hours"}
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        fig = px.box(
            resolution,
            title="Resolution Time Outliers",
            labels={"value": "Resolution Hours"}
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        # IQR calculation
        q1 = resolution.quantile(0.25)
        q3 = resolution.quantile(0.75)
        iqr = q3 - q1

        lower = q1 - 1.5 * iqr
        upper = q3 + 1.5 * iqr

        outliers = resolution[
            (resolution < lower) |
            (resolution > upper)
        ]

        stats = pd.DataFrame({
            "Metric": [
                "Mean Hours",
                "Median Hours",
                "Standard Deviation",
                "Skewness",
                "IQR",
                "Outlier Count",
                "Outlier Percentage"
            ],
            "Value": [
                resolution.mean(),
                resolution.median(),
                resolution.std(),
                resolution.skew(),
                iqr,
                len(outliers),
                len(outliers) / len(resolution) * 100
            ]
        })

        st.subheader("Statistical Summary")

        st.dataframe(
            stats.round(2),
            use_container_width=True,
            hide_index=True
        )

        st.caption(
            "IQR thresholds are recalculated "
            "for the selected filters."
        )

# TAB 4: Geographic analysis
with tab4:

    st.header("Geographic Complaint Hotspots")

    map_data = filtered.loc[
        (filtered["usable_coordinates"] == 1) &
        filtered["latitude"].between(40.4, 41.0) &
        filtered["longitude"].between(-74.3, -73.6),
        ["latitude", "longitude"]
    ].copy()

    if not map_data.empty:

        st.caption(
            f"Mapping up to 10,000 of "
            f"{len(map_data):,} NYC-area coordinates."
        )

        if len(map_data) > 10000:
            map_data = map_data.sample(
                10000,
                random_state=42
            )

        st.map(map_data)

    else:
        st.warning(
            "No usable NYC-area coordinates."
        )

    borough_summary = (
        filtered.groupby("borough")
        .agg(
            total_requests=("unique_key", "count"),
            closed_requests=("is_closed", "sum")
        )
        .reset_index()
    )

    borough_summary["closure_rate"] = (
        borough_summary["closed_requests"] /
        borough_summary["total_requests"] * 100
    ).round(2)

    st.subheader("Borough Closure Summary")

    st.dataframe(
        borough_summary,
        use_container_width=True,
        hide_index=True
    )

# TAB 5: Data explorer
with tab5:

    st.header("Explore Filtered Records")

    st.dataframe(
        filtered.head(1000),
        use_container_width=True
    )

    st.caption(
        "Preview limited to 1,000 records. "
        "Download includes all filtered records."
    )

    st.download_button(
        label="Download Filtered Data",
        data=filtered.to_csv(index=False),
        file_name="urbanpulse_filtered_data.csv",
        mime="text/csv"
    )

# Footer
st.divider()

st.caption(
    "Developed by Selvabharathi | "
    "GUVI AIML UrbanPulse NYC Project"
)
