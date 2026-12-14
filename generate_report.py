
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from pathlib import Path

doc = Document()

style = doc.styles["Normal"]
style.font.name = "Calibri"
style.font.size = Pt(11)

# Cover page
doc.add_paragraph("\n\n")

title = doc.add_heading("URBANPULSE NYC", 0)
title.alignment = WD_ALIGN_PARAGRAPH.CENTER

p = doc.add_paragraph(
    "NYC 311 Service Request Analytics"
)
p.alignment = WD_ALIGN_PARAGRAPH.CENTER

doc.add_paragraph("\n")

p = doc.add_paragraph("FINAL PROJECT REPORT")
p.alignment = WD_ALIGN_PARAGRAPH.CENTER

p = doc.add_paragraph(
    "\nSubmitted by\nSelvabharathi\n\n"
    "GUVI – Artificial Intelligence and Machine Learning\n"
    "December 2026"
)
p.alignment = WD_ALIGN_PARAGRAPH.CENTER

doc.add_page_break()

# Introduction
doc.add_heading("1. Project Introduction", 1)

doc.add_paragraph(
    "UrbanPulse NYC is an end-to-end data analytics "
    "project that examines New York City's 311 service "
    "requests to identify complaint patterns, agency "
    "workloads and resolution performance."
)

# Problem statement
doc.add_heading("2. Problem Statement", 1)

doc.add_paragraph(
    "Urban service requests generate large volumes of "
    "data. Analyzing these records helps identify "
    "frequent complaints, geographic concentration "
    "and operational performance patterns."
)

# Objectives
doc.add_heading("3. Project Objectives", 1)

objectives = [
    "Extract 100,000 records using the NYC Open Data API.",
    "Perform data cleaning and feature engineering.",
    "Analyze complaint and resolution patterns.",
    "Store cleaned records in MySQL.",
    "Perform 15 SQL analyst investigations.",
    "Develop an interactive Streamlit dashboard."
]

for item in objectives:
    doc.add_paragraph(item, style="List Bullet")

# Technologies
doc.add_heading("4. Tools and Technologies", 1)

doc.add_paragraph(
    "Python, Pandas, NumPy, MySQL, SQLAlchemy, "
    "Matplotlib, Seaborn, Plotly, Streamlit, "
    "VS Code, Git and GitHub."
)

# Architecture
doc.add_heading("5. Project Architecture", 1)

workflow = [
    "NYC Open Data API",
    "Data Extraction",
    "Data Cleaning and Feature Engineering",
    "Exploratory Data Analysis",
    "MySQL Database",
    "SQL Analyst Investigations",
    "Streamlit Dashboard"
]

for i, item in enumerate(workflow, 1):
    doc.add_paragraph(f"{i}. {item}")

# Extraction
doc.add_heading("6. Data Extraction", 1)

doc.add_paragraph(
    "Data was extracted from the NYC Open Data API "
    "using Python requests, pagination and retry "
    "handling. A total of 100,000 unique service "
    "requests were collected."
)

doc.add_paragraph(
    "API: https://data.cityofnewyork.us/resource/"
    "erm2-nwe9.json"
)

# Cleaning
doc.add_heading("7. Data Cleaning and Feature Engineering", 1)

doc.add_paragraph(
    "Data cleaning included duplicate validation, "
    "missing-value assessment, date conversion, "
    "resolution duration calculation and creation "
    "of analytical features."
)

def add_table(rows):

    table = doc.add_table(rows=1, cols=2)
    table.style = "Light Shading Accent 1"

    table.rows[0].cells[0].text = "Metric"
    table.rows[0].cells[1].text = "Value"

    for metric, value in rows:
        cells = table.add_row().cells
        cells[0].text = metric
        cells[1].text = str(value)

add_table([
    ("Raw Records", "100,000"),
    ("Cleaned Records", "100,000"),
    ("Original Columns", "25"),
    ("Cleaned Columns", "43"),
    ("Duplicate IDs", "0"),
    ("Closed Requests", "99,317"),
    ("Open Requests", "683"),
    ("Invalid Resolution Records", "4")
])

# Statistics
doc.add_heading("8. Statistical Analysis", 1)

add_table([
    ("Valid Resolution Records", "99,313"),
    ("Mean Resolution", "194.02 hours"),
    ("Median Resolution", "11.19 hours"),
    ("Standard Deviation", "785.64 hours"),
    ("Variance", "617232.92"),
    ("Skewness", "8.14"),
    ("IQR", "44.23"),
    ("Outlier Count", "13,761"),
    ("Outlier Percentage", "13.86%")
])

doc.add_paragraph(
    "The resolution-time distribution is highly "
    "right-skewed. The median provides a more "
    "representative measure of typical resolution "
    "duration than the mean."
)

# EDA charts
doc.add_page_break()
doc.add_heading("9. Exploratory Data Analysis", 1)

chart_details = [
    ("01_resolution_histogram.png",
     "Resolution Time Distribution"),
    ("02_resolution_boxplot.png",
     "Resolution Time Outliers"),
    ("03_top_complaints.png",
     "Top Complaint Categories"),
    ("04_borough_analysis.png",
     "Borough Analysis"),
    ("05_agency_workload.png",
     "Agency Workload"),
    ("06_monthly_trend.png",
     "Monthly Request Distribution"),
    ("07_hourly_demand.png",
     "Hourly Demand"),
    ("08_weekday_analysis.png",
     "Weekday Analysis"),
    ("09_closure_analysis.png",
     "Closure Analysis"),
    ("10_missing_values.png",
     "Missing Values Analysis")
]

chart_count = 0

for filename, caption in chart_details:

    path = Path("outputs/charts") / filename

    if path.exists():

        doc.add_heading(
            f"9.{chart_count + 1} {caption}", 2
        )

        doc.add_picture(
            str(path),
            width=Inches(5.8)
        )

        doc.paragraphs[-1].alignment = (
            WD_ALIGN_PARAGRAPH.CENTER
        )

        chart_count += 1

    else:
        print(f"Missing chart: {filename}")

# MySQL
doc.add_page_break()
doc.add_heading("10. MySQL Database Integration", 1)

add_table([
    ("Database", "urban_pulse_db"),
    ("Table", "nyc_311_requests"),
    ("Total Records", "100,000"),
    ("Unique IDs", "100,000"),
    ("Duplicate IDs", "0"),
    ("Total Columns", "43")
])

# SQL investigations
doc.add_heading("11. SQL Analyst Investigations", 1)

investigations = [
    "Total distinct request volume",
    "Top 10 complaint categories",
    "Agency workload distribution",
    "Request volume by borough",
    "Monthly request distribution",
    "Demand by weekday and hour",
    "Request status distribution",
    "Descriptive statistics",
    "Median resolution by complaint",
    "Median resolution by agency",
    "IQR-based outlier analysis",
    "Resolution-time distribution",
    "Geographic complaint concentration",
    "Closure-rate comparison",
    "High-volume and slow-resolution categories"
]

for i, item in enumerate(investigations, 1):
    doc.add_paragraph(f"{i}. {item}")

doc.add_paragraph(
    "SQL queries are available in sql_analysis.sql."
)

# Dashboard
doc.add_heading("12. Streamlit Dashboard", 1)

doc.add_paragraph(
    "An interactive dashboard was developed using "
    "Streamlit with MySQL database connectivity."
)

features = [
    "Five Key Performance Indicators",
    "Borough, agency, complaint and month filters",
    "Complaint and agency analysis",
    "Temporal demand analysis",
    "Resolution performance analysis",
    "Geographic complaint mapping",
    "Data explorer and CSV download"
]

for item in features:
    doc.add_paragraph(item, style="List Bullet")

# Optional dashboard screenshot
dashboard = Path("outputs/dashboard.png")

if dashboard.exists():
    doc.add_picture(
        str(dashboard),
        width=Inches(5.8)
    )

# Findings
doc.add_heading("13. Key Findings", 1)

findings = [
    "Residential noise is the leading complaint "
    "category in the extracted sample.",

    "NYPD handles the highest request volume.",

    "The recorded closure rate is approximately 99.32%.",

    "The median resolution duration is 11.19 hours.",

    "Approximately 13.86% of valid resolution records "
    "are identified as IQR-based outliers."
]

for item in findings:
    doc.add_paragraph(item, style="List Bullet")

# Limitations
doc.add_heading("14. Project Limitations", 1)

doc.add_paragraph(
    "The extracted sample contains 97,890 records "
    "from January 2025 and 2,110 records from "
    "October 2025. Therefore, the findings do not "
    "represent complete annual demand."
)

doc.add_paragraph(
    "Recorded closure does not necessarily confirm "
    "that the underlying complaint was fully resolved. "
    "Zero-duration records require further investigation."
)

doc.add_paragraph(
    "The high-volume analysis uses 1,000 requests "
    "and 72 hours as analytical thresholds, "
    "not official service-level agreements."
)

# Conclusion
doc.add_heading("15. Conclusion", 1)

doc.add_paragraph(
    "UrbanPulse NYC demonstrates an end-to-end "
    "analytics workflow combining Python, SQL, "
    "statistical analysis and interactive "
    "visualization. The project provides insights "
    "into urban service request patterns and "
    "recorded operational performance."
)

# References
doc.add_heading("16. References", 1)

doc.add_paragraph("NYC Open Data: https://opendata.cityofnewyork.us/")
doc.add_paragraph("Python: https://www.python.org/")
doc.add_paragraph("MySQL: https://www.mysql.com/")
doc.add_paragraph("Streamlit: https://streamlit.io/")

# Save report
Path("outputs").mkdir(exist_ok=True)

output = Path("outputs/UrbanPulse_NYC_Project_Report.docx")

doc.save(str(output))

print("=" * 55)
print("PROJECT REPORT GENERATED SUCCESSFULLY")
print("=" * 55)
print("Submitted by: Selvabharathi")
print(f"Charts included: {chart_count}/10")
print(f"Saved: {output}")
print("=" * 55)
